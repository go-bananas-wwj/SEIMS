<!-- From: /workspace/SEIMS/AGENTS.md -->
# SEIMS Agent Instructions

## Scope & routing
- 根 `AGENTS.md` 仅收录项目级**不可推断**的陷阱与规范； basin 专属规则见 `data/<basin>/AGENTS.md` 或 `knowledge/`。
- `seims/agent/` 自成框架，其内部 AGENTS.md 仅用于工具/流水线变更。

## Non-discoverable commands

### MongoDB lifecycle（critical）
- MongoDB 数据在 `/workspace/seims-dev/mongo_data`（WiredTiger，源自 Docker `mongo:7`）。
- **启动**：`mongod --dbpath /workspace/seims-dev/mongo_data --fork --logpath /var/log/mongod.log --bind_ip 127.0.0.1`
  - 若 `WiredTiger.lock: Device or resource busy`，删除锁文件：`rm /workspace/seims-dev/mongo_data/WiredTiger.lock`
  - 数据目录原属 UID 999（Docker mongo），新 `mongodb` 用户为 UID 106。需以 root 运行或 `chown -R 106:112`。
- **禁止 `systemctl start mongod`** — 本容器无 systemd。

### Model execution
- C++ 二进制路径：`build/seims/bin/seims_project/seims_omp`
- Storm 模式示例：
  ```bash
  cd data/Andrews_Forest/demo_AndrewsForest30m_model
  /workspace/SEIMS/build/seims/bin/seims_project/seims_omp \
    -modeldir /workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model \
    -cfgname storm -simu_mode 1 -fdir_mtd 0 -lyr_mtd 1 -nthread 4
  ```
- 输出目录：`storm/OUTPUT_D8_<LYRMTD>--/`（自动命名）。`af_evaluate.py` 自动识别最新输出。
- **运行时间**：完整模型运行通常需要 **5–10 分钟**（Storm 模式，单线程），**前台 Shell 命令有 300 秒硬限制，后台任务默认仅 60 秒超时，两者均不够**。正确做法：用 `nohup` 启动模型/扫描脚本（如 `nohup env PYTHONPATH=seims python3 scripts/xxx.py > log.txt 2>&1 &`），然后定期 `ps` 检查进程状态，或读取日志文件确认完成。绝对不要依赖 `run_in_background=true` 的默认超时。
- **并行调参**：本机有 16 核可用。参数扫描时，每个模型应使用 `-thread 1`（单线程避免内部竞争），同时启 16 个进程各跑一组参数，实现 16 组并行。不要给单个模型分配多线程。

### Python environment
- 始终使用 `pyseims` conda 环境（已激活于 `/opt/conda/envs/pyseims`）。
- `pygeoc` 必须 ≥0.3.6（GitHub master）。conda 默认 0.3.1 缺少 `TauDEMExtFiles`。
  ```bash
  pip install --upgrade "https://github.com/lreis2415/PyGeoC/archive/master.zip"
  ```

## Landmines / do-not-touch areas

### 1. param.cali 不自动加载到 MongoDB
- `seims_omp` 读取 MongoDB `PARAMETERS_SPEC`，**不读** `storm/param.cali`。
- 编辑 `param.cali` 后，**必须**调用 `ImportCalibratedParameters()`（Python API）或手动更新 `PARAMETERS_SPEC`，否则下次运行仍用旧参数。

### 2. 暴雨模式降水单位陷阱
- **youwuzhen** `pcp_5min.csv`：值为 **mm/5min**（逐时段累计）。预处理脚本在 timestep < 3600s 时自动 ×12 转 mm/h。
- **Andrews Forest** `pcp_Intensity_5min.csv`：值为 **mm/h**（强度）。脚本通过检测文件名中的 `intensity` 自动跳过转换。
- **不要手动乘系数**。手工修改 MongoDB `DATA_VALUES` 极易出错；优先改 CSV 后重新预处理。

### 3. Andrews Forest meteo_daily.csv 已损坏
- 仓库中的 `data/Andrews_Forest/data_prepare/climate/meteo_daily.csv` 被意外覆盖为 youwuzhen 数据（1995–）。
- **预处理前必须从 `meteo_storm.csv` 重新聚合生成日值**，不可直接使用该文件。

### 4. GridFS NODATA 导致 NaN 级联
- `0_POROSITY` 含 `0.0` → `PERCO_DARCY` 除零 → NaN 沿 `GW_RSVR` → `CH_DW/IKW_CH` → 全部 `-nan`。
- `0_CLAY` / `0_SAND` 含 `-9999` → `CalPow(-9999, 2)` 溢出 → `inf` → NaN。
- 出现**全部 `-nan` 输出**时，优先检查上述字段，并将 NODATA 替换为小的正默认值（Porosity=0.001，Clay/Sand=0.0）。

### 4b. GridFS `INCLUDE_NODATA` 元数据是 `ReadRasterData` 的硬约束
- `MongoGridFs::GetFile()` 构造的 BSON 查询固定包含 `{"metadata.INCLUDE_NODATA": "..."}`。
- `DataCenterMongoDB::ReadRasterData` 传入的 opts 永远含 `HEADER_INC_NODATA: "FALSE"`，因此 GridFS 文件必须携带 `metadata.INCLUDE_NODATA: "FALSE"`（或 `"TRUE"`）。
- **缺失该字段会导致 `Load XXXXX failed!`，即便文件存在且数据正确。**
- `CELLSNUM` 必须等于有效单元数（如 Andrews Forest 为 68406），**不能**填全图尺寸（122767）。

### 5. 峰现时间滞后：数据损坏与结构性原因并存
- **2026-04-25 关键发现**：旧 `0_SLOPE` GridFS 严重损坏（平均坡度 0.0011 rad，中位数 0，99.7% cell < 0.01）。已从 DEM 重新计算并修复。
- 坡度修复后 `TimeToPeakError` 从 **220 h 改善到约 65 h**，但仍严重滞后。
- `CH_DW` 已替换为 `IKW_CH` 以减少数值弥散。
- 剩余滞后候选原因：
  - `IKW_IF` 壤中流速基于达西定律，未考虑 macropore 优势流；HJ Andrews 火山灰土壤表层 Ks > 1000 mm/h，但 `IKW_IF` 以垂直 `ks` 近似水平流，可能仍偏慢。
  - **缺失融雪模块（SNO_SP）** — AF 2 月洪水多为 rain-on-snow，融雪可能贡献 30–50% 径流。
- **不要期望仅靠参数 sweep 修复峰现时间**，但坡度数据损坏是本次滞后的首要原因。

### 6. mongoc_cursor_more 废弃导致 VC 参数/输出完全不加载
- `mongoc_cursor_more()` 在 libmongoc 中已废弃，对已 exhausted cursor **恒返回 false**
- 影响三处代码：
  - `ReadCalibrateParametersInDB()`：PARAMETERS_SPEC 参数完全不被读取 → VC 参数全部失效
  - `GetSelectedFileOutVector()`：FILE_OUT_SPEC 输出配置不被读取 → 模型不写输出文件
  - `GetInitialFileOutMap()`：FILE_OUT 可用输出项不被读取 → origin_out_items_ 为空
- **修复**：全部改为 `while (mongoc_cursor_next(cursor, &info))`
- **后果**：此前所有 VC 参数（FAST_RATIO、ANISOTROPY 等）实际运行的是 PARAMETERS 表默认值

### 7. FILE_OUT_SPEC 查询 use-after-free（已修复）
- `DataCenterMongoDB::GetSelectedFileOutVector()` 第 340 行在 `else` 分支前调用 `bson_destroy(b)`
- 当 FILE_OUT_SPEC 存在且 task 匹配时，else 分支使用已释放 bson → **segfault (exit 139)**
- **修复**：延迟 `bson_destroy(b)` 到 if-else 分支内部和函数末尾
- **Workaround（紧急恢复）**：删除 FILE_OUT_SPEC 集合，回退到 file.out
  ```python
  db.drop_collection('FILE_OUT_SPEC')
  ```

### 8. MongoDB 重建后 PARAMETERS 表不完整
- 仅运行 `initial_params_from_txt()` 只会导入 200+ 参数，缺失 terrain/soil 等 200+ 参数
- **必须同时运行**：
  1. `db_import_model_parameters.py` → PARAMETERS 表
  2. `spatial_raster_to_mongodb.py` → SPATIAL GridFS
  3. `model_initial_outputs.py` → FILE_OUT, FILE_IN 等
- **重建后验证**：PARAMETERS 表应有 **400+** 条记录

## Task-specific constraints

### Preprocessing a new basin
1. 确保 MongoDB 已启动。
2. 检查 `preprocess_linux.ini` 路径为 Linux 风格（部分 checked-in 模型仍用 Windows 绝对路径）。
3. 从仓库根目录执行：
   ```bash
   PYTHONPATH=seims python3 -c "from preprocess.main import workflow; workflow()" -ini <path/to/preprocess.ini>
   ```
4. 导入后验证 `SPATIAL.files` 关键字段（Porosity、Clay、Sand、SoilDepth）无 `-9999`。

### Calibration workflow
1. 编辑 `storm/param.cali`。
2. 导入到 MongoDB（`ImportCalibratedParameters` 或更新 `PARAMETERS_SPEC`）。
3. **验证** `PARAMETERS_SPEC` 含 `VALUE` 字段（非仅 `IMPACT`）；VC 模式下 C++ `GetAdjustedValue()` 直接读取 `VALUE`。
4. **运行模型前必须确认输入数据正确性（强制）**：
   - 原始数据路径：`/workspace/SEIMS/data/Andrews_Forest/data_prepare/`
   - 备份路径：`/workspace/SEIMS/data_backup/`
   - 数据来源：https://andlter.forestry.oregonstate.edu/data/abstract.aspx?dbcode=MS001
   - **校验清单**：
     1. `climate/meteo_daily.csv` 应为 Andrews Forest 数据（1995~），**非 youwuzhen 数据**
     2. `climate/meteo_storm.csv` 时段应为 2015-02-01 ~ 2015-02-16
     3. `climate/pcp_Intensity_5min.csv` 值应为 **mm/h（强度）**，非 mm/5min
     4. `spatial/` 下 DEM、土壤、土地利用栅格文件存在且大小合理
     5. `lookup/soil_properties_lookup.csv` 应为 **SSURGO MUKEYs**，非 youwuzhen 的 231xxxxx 编码
   - **若发现异常**：立即停止运行，从 `data_backup/` 恢复，或从上述网站重新下载
   - `PARAMETERS_SPEC.TASK` 必须与模型运行时的 task name 一致（默认 `SingleRun`）。
   - 检查 GridFS 关键字段无异常值：`0_POROSITY` 无 0 或负数、`0_FIELDCAP` 无 0、`0_SOILDEPTH` 无 0、`0_CLAY`/`0_SAND` 无 -9999。
   - 检查 `SOILLOOKUP` 集合是否为当前流域的正确数据。
   - 若刚修复过土壤/地形数据，确认已重新编译 C++ 模型（`make seims_omp`）。
5. **MongoDB 重建 checklist**（若刚重建数据库）：
   - PARAMETERS 表 ≥ 400 条记录
   - SPATIAL.files ≥ 1000 条，SPATIAL.chunks ≥ 2000 条
   - climate data ≥ 10M 条记录
   - FILE_OUT、FILE_IN、SITELIST、REACHES 集合存在
6. 运行模型（见上方【运行时间】警告，务必后台运行并等待完成）。
7. 用 `seims/agent/tools/af_evaluate.py` 评估（自动识别最新 OUTPUT）。
8. 若 benchmark NSE < 0，先检查水文过程线形态与输入数据完整性 — **数据损坏无法通过 NSGA-II 修复**。

### Andrews Forest storm-specific parameters（latest）
| 参数 | 推荐值 | 说明 |
|------|--------|------|
| MANNING | 0.08 | 森林坡面流，文献 0.05–0.15 |
| Conductivity | 15 mm/h | HJ Andrews 火山灰土壤表层 Ks > 1000 mm/h，15 为等效剖面值 |
| GW0 | 80 mm | 初始地下水储量 |
| Kg | 0.1 | 地下水消退系数（1/day） |
| MOIST_IN | 0.85 | 初始土壤含水率（已从 0.95 下调以降低基流） |
- `0_SLOPE` 单位：**tan(slope)**（drop/distance），非角度或弧度。`IKW_CH` 通过 `IKW_OL` 输出获得弧度坡度，故 `0_SLOPE` 主要用于 `IKW_IF` 和 `PI_MCS`。

## Language & communication
- **所有思考、标注和回复必须使用中文。**
- 代码注释、git commit message、文档等优先使用中文，除非项目已有明确英文规范。

## Git discipline（强制）
- **每次修改代码或配置前，必须先执行 `git commit`** 保存当前状态。
- **修改完成后，立即执行 `git commit`** 记录变更。
- Commit message 使用中文，示例：
  - `git commit -m "调整 MANNING 参数从 0.05 到 0.08"`
  - `git commit -m "修复 IKW_IF 中 macropore flow 的流速计算"`
- **模块替换前后必须提交**：
  ```bash
  git commit -m "Before replacing CH_DW with IKW_CH"
  # 修改 config.fig
  git commit -m "Replace CH_DW with IKW_CH"
  ```

## Effect evaluation criteria
- 每次参数调整或代码修改后，必须运行模型并计算：
  - **NSE**：目标 > 0.5（良好），> 0.75（优秀）
  - **PBIAS**：目标 |PBIAS| < 15%
  - **PeakError**：目标 < 20%
  - **TimeToPeakError**：目标 < 12h（AF 流域物理响应约 16h）
- **数据重建后首次运行必须验证 NSE 与历史基准的一致性**（允许 ±0.01 偏差）
  - 若 NSE 偏差 > 0.05，**优先检查 PARAMETERS 表完整性**（应有 400+ 条）而非调参
  - 重建后基准：NSE ≈ 0.463，PBIAS ≈ 0.5%，TTP ≈ 7.9h
- **模型运行时间**：完整模型运行约 5–7 分钟（子时间步=2）或更久，**前台 300 秒限制不适用**。请使用 `run_in_background=true` + `timeout=7200` 后台运行，等待完成后再评估。
- **每次实验结果必须保存到 `/workspace/SEIMS/challenges/<描述>/`**（无论成败）：包含 `Q.txt`、`evaluation_report.md`、`hydrograph_comparison.png`、`param.cali`。命名示例：`challenges/SUBSTEP2_KG03_GW10/`。

## Research strategy
- 以下情况**优先使用网络搜索**：
  - 模块物理机制不确定（如 SNO_SP 参数设置）
  - 数值方法有疑惑（如扩散波 vs 运动波适用条件）
  - 流域水文特征需文献支持（如 Andrews Forest rain-on-snow 机制）
  - 代码行为与预期不符，且无法从现有代码推断
- 搜索后关键结论写入 `findings.md`，引用来源记入 `knowledge/SEIMS_Storm_Model_Adjustments.md`。

## Parallel parameter scanning

本机有 **80 核**，支持大规模并行参数扫描。正确使用可将扫描效率提升 10–50 倍。

### 核心原理
- 每个模型实例使用 `-thread 1`（避免模块内部 OpenMP 竞争）
- 每个实例使用独立的 `-task <name>`，输出到独立的 `OUTPUT_D8_DOWNUP-<name>--/` 目录
- 在 MongoDB `PARAMETERS_SPEC` 中为每个 task 预先插入完整的参数记录
- 使用 `multiprocessing.Pool` 并行启动

### 关键约束
1. **必须包含完整参数**：`PARAMETERS_SPEC` 的 task 记录必须包含**所有**被覆盖的参数。缺失的参数将回退到 `PARAMETERS` 表默认值，导致与 `SingleRun` 基准不一致。
2. **输出目录独立**：`-task` 非 `SingleRun` 时，目录名为 `OUTPUT_D8_DOWNUP-<task>--/`；`SingleRun` 时不含 task 名。同时运行多个 `SingleRun` 会互相覆盖。
3. **MongoDB 并发安全**：多个进程同时读取 `PARAMETERS_SPEC` 和气象数据是安全的（只读）。写入（插入参数记录）需在启动模型前完成。

### 使用示例
```bash
cd /workspace/SEIMS
PYTHONPATH=seims python3 scripts/parallel_param_scan_v2.py
```

脚本默认扫描 `CH_N × FAST_RATIO` 的 16 组组合，使用 16 个工作进程，约 **6 分钟**完成。修改 `build_param_grid()` 可自定义扫描空间。

### 历史教训
- **2026-04-30**：首次验证并行扫描可行，但 `base_params` 遗漏 `ANISOTROPY` 等参数，导致并行结果与串行基准不一致（NSE 差 0.05+）。修复：在脚本中显式包含所有 `SingleRun` 覆盖参数。
- **2026-05-01**：MongoDB 重建后 PARAMETERS 仅 200+ 条，缺失 terrain/soil 参数，模型初始化失败。修复：必须同时运行 `spatial_raster_to_mongodb.py` 和 `model_initial_outputs.py`。
