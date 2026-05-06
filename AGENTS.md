# SEIMS Agent Instructions

<!-- 本文件面向 AI coding agent，假设读者对项目一无所知。 -->
<!-- 根 AGENTS.md 仅收录项目级不可推断的陷阱与规范；basin 专属规则见 data/<basin>/AGENTS.md 或 knowledge/。 -->
<!-- seims/agent/ 自成框架，其内部 AGENTS.md 仅用于工具/流水线变更。 -->

## Project Overview

**SEIMS** (Spatially Explicit Integrated Modeling System) 是一个轻量级、模块化、支持并行计算的流域水文过程模拟框架，使用 C++ 与 Python 实现，跨平台兼容。

- **核心能力**：以"即插即用"方式构建和运行流域过程模型（水文、侵蚀、营养盐、植物生长、BMP 管理），并支持最佳管理措施 (BMP) 的情景优化。
- **算法来源**：整合自 SWAT、LISEM、WetSpa Extension、DHSVM、CASC2D 等。
- **模拟模式**：支持日尺度 (daily, `simu_mode=0`) 和暴雨事件尺度 (storm, `simu_mode=1`)。
- **并行支持**：OpenMP (`seims_omp`) 与 MPI+OpenMP (`seims_mpi`)。
- **版本**：Python 包 `__version__ = "2.3"`（定义于 `seims/__init__.py`）。
- **官方仓库**：https://github.com/lreis2415/SEIMS
- **在线文档**：https://lreis2415.github.io/SEIMS/ (英文) / https://lreis2415.github.io/SEIMS/zh-cn/ (中文)

## Key Configuration Files

| 文件 | 作用 | 说明 |
|------|------|------|
| `CMakeLists.txt` (根 + `seims/`) | C++ 构建配置 | 根文件驱动全局，`seims/CMakeLists.txt` 添加子目录。CMake ≥ 3.1。 |
| `seims/pyseims_env.yml` | Conda 环境定义 | Python 3.9 + gdal<3.6 + 若干依赖。创建方式：`conda env create -f seims/pyseims_env.yml`。 |
| `seims/requirements.txt` | pip 依赖补充 | 包含 SALib、scoop、DEAP、PyGeoC 的 GitHub master 直链。**不要直接 `pip install -r`**，应通过 conda 环境创建。 |
| `.editorconfig` | 代码风格约束 | 4 空格缩进、UTF-8、LF 换行。适用于 `*.py`、`*.h`、`*.cpp`、`*.hpp`、`*.c`、`*.cc`。 |
| `seims/seims_model_cfg_template.ini` | 模型运行配置模板 | 定义 MongoDB 连接、模拟时段、并行线程数、流向与分层方法等。 |
| `.github/workflows/*.yml` | CI/CD 流水线 | Ubuntu (GCC)、Windows (MSVC)、macOS (AppleClang) 三平台自动构建。 |
| `docker/Dockerfile.TauDEMext` | Docker 镜像 | 基于 Debian 的 TauDEM_ext 构建镜像。 |
| `docker/Dockerfile.test` | 测试镜像 | 基于 miniconda3，使用 conda-pack 打包 `pyseims` 环境。 |

**注意**：本项目**没有** `setup.py`、`pyproject.toml`、`package.json` 或 `Cargo.toml`。Python 代码**不是** pip 可安装包，使用时需通过 `PYTHONPATH=seims` 引入。

## Technology Stack

| 层级 | 技术 |
|------|------|
| 核心模拟引擎 | C++11, CMake, OpenMP, MPI (必须) |
| 地理/栅格处理 | GDAL, TauDEM_ext (地形分析扩展) |
| 数据存储 | MongoDB (WiredTiger), BSON, GridFS |
| 预处理/后处理/校准 | Python 3.9, conda 环境 `pyseims` |
| Python 关键依赖 | `PyGeoC` (≥0.3.6), `GDAL`, `pymongo`, `numpy`, `matplotlib`, `DEAP`, `scoop`, `SALib`, `Shapely`, `networkx` |
| 测试框架 | GoogleTest (C++), 集成演示脚本 (Python) |
| CI/CD | GitHub Actions (Linux/Ubuntu, Windows, macOS) |

## Project Structure

```
SEIMS/
├── CMakeLists.txt              # 根构建脚本，驱动全部 C++ 代码
├── seims/
│   ├── src/                    # C++ 源码
│   │   ├── ccgl/               # 通用跨平台地理库 (GDAL/GridFS/工具)，含独立测试
│   │   ├── seims_main/         # 核心模拟框架
│   │   │   ├── base/           # 静态库: util, data, bmps, module_setting, common_algorithm
│   │   │   ├── modules/        # ~40+ 动态模块 (.so)，按 8 个领域分类
│   │   │   │   ├── climate/    # ITP, TSD_RD
│   │   │   │   ├── hydrology/  # 暴雨模块: IKW_IF, IKW_OL, IKW_CH, GW_RSVR, PERCO_DARCY, SUR_SGA, etc.
│   │   │   │   ├── hydrology_longterm/  # 长序列模块: PET_*, SNO_*, SOL_WB, MUSK_CH, etc.
│   │   │   │   ├── erosion/    # MUSLE_I30, SERO_MUSLE, KinWavSed_*, etc.
│   │   │   │   ├── nutrient/   # NutrCH_QUAL2E, NutrGW, etc.
│   │   │   │   ├── ecology/    # AET_PTH, PG_EPIC, PG_ORYZA
│   │   │   │   ├── management/ # NPSMGT, PLTMGT_SWAT
│   │   │   │   └── test/       # 模块测试占位
│   │   │   └── main/           # 入口程序
│   │   │       ├── main_omp/   # seims_omp 可执行文件
│   │   │       └── main_mpi/   # seims_mpi 可执行文件
│   │   ├── field_partition/    # 预处理工具: fieldpartition
│   │   ├── grid_layering/      # 预处理工具: grid_layering (需 MongoDB)
│   │   ├── iuh/                # 预处理工具: iuh
│   │   ├── taudem/             # TauDEM_ext 地形分析工具
│   │   ├── metis/              # METIS 图划分库
│   │   └── test/               # C++ 测试 (GoogleTest)
│   ├── preprocess/             # Python 数据预处理与 MongoDB 导入
│   ├── postprocess/            # Python 后处理与绘图
│   ├── calibration/            # NSGA-II 参数校准
│   ├── parameters_sensitivity/ # SALib 敏感性分析
│   ├── scenario_analysis/      # BMP 情景分析
│   ├── utility/                # I/O、配置解析、绘图工具
│   ├── agent/                  # Agent 自动化框架 (cli, core, knowledge, tools, pipeline_configs)
│   ├── test/                   # Python 集成演示脚本 (demo_*.py)
│   ├── run_seims.py            # Python 驱动入口，封装 C++ 二进制调用
│   ├── requirements.txt        # pip 依赖 (警告：不要直接 pip install -r)
│   └── pyseims_env.yml         # conda 环境定义
├── data/
│   ├── Andrews_Forest/         # 当前活跃流域
│   │   ├── data_prepare/       # 原始输入 (气候/空间/lookup/观测)
│   │   └── demo_AndrewsForest30m_model/  # 可运行模型实例
│   └── youwuzhen/              # 另一示例流域
├── scripts/                    # 参数扫描、评估、绘图等辅助脚本
├── cmake/                      # CMake 模块与 Find 脚本
├── doc/                        # Doxygen 文档源文件 (en + zh-cn)
├── docker/                     # Docker 镜像定义
└── challenges/                 # 实验结果存档目录
```

每个模块类别目录（如 `modules/hydrology/`）下都有独立的 `CMakeLists.txt`，负责将该类别下的源文件编译为动态库。

## Build System & Commands

### 构建前提
- CMake ≥ 3.1
- C++11 编译器 (GCC/Clang/MSVC)
- **MPI (必须)**，OpenMPI、MPICH 或 MSMPI
- OpenMP (可选但推荐)
- GDAL
- MongoDB C driver (bson + mongoc)

### 首次构建
```bash
cd /workspace/SEIMS
mkdir -p build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
```

### 常用构建目标
| 目标 | 说明 |
|------|------|
| `make seims_omp` | 主程序 (OpenMP 版) |
| `make seims_mpi` | 主程序 (MPI+OpenMP 版) |
| `make fieldpartition` | 流域划分预处理 |
| `make grid_layering` | 网格分层预处理 |
| `make iuh` | 瞬时单位线计算 |
| `make -j$(nproc)` | 全部目标 |

### CMake 选项
- `-DBUILD_TAUDEMEXT=0` — 跳过 TauDEM_ext 构建
- `-DUNITTEST=1` — 构建 CCGL 与 SEIMS 单元测试
- `-DFLOAT64` — 使用 double 精度
- `-DSEIMS_DOC=1` — 构建 Doxygen 文档

### 构建产物路径
- C++ 主程序：`build/seims/bin/seims_project/seims_omp`
- 动态模块库：`build/seims/bin/seims_project/lib<MODULE_NAME>.so`
- 预处理工具：`build/seims/bin/*/fieldpartition`, `grid_layering`, `iuh`

## Testing Instructions

### C++ 测试
基于 GoogleTest，通过 CMake 控制：
```bash
cd build
cmake .. -DUNITTEST=1
make -j$(nproc)
# 运行 CCGL 测试
./seims/bin/ccgl/unittest
# 运行框架测试
./seims/bin/seims_project/seims_ut_exec
```

### Python 集成演示
`seims/test/` 下包含针对 `youwuzhen` 流域的端到端演示脚本：
```bash
cd seims/test
python demo_preprocess.py -name youwuzhen
python demo_runmodel.py -name youwuzhen
python demo_postprocess.py -name youwuzhen
# 校准与敏感性分析需 scoop
python -m scoop -n 2 demo_calibration.py -name youwuzhen
python -m scoop -n 2 demo_parameters_sensitivity.py -name youwuzhen
```

### 环境健康检查
```bash
python seims/pyseims_check.py
```

## Code Style Guidelines

### C++
- **无自动化格式配置** (无 `.clang-format`、`.clang-tidy`)。
- 遵循项目既有约定：
  - 类名 `CamelCase`，宏/常量 `ALL_CAPS`
  - 缩进 4 空格 (由 `.editorconfig` 约束)
  - 源文件编码 UTF-8，行尾 LF
- 模块开发指南见 `doc/en/write_code/` 与 `doc/zh-cn/write_code/`。

### Python
- **无 linting/formatting 配置文件** (无 `.flake8`、`.pylintrc`、`pyproject.toml` 等)。
- 遵循 `.editorconfig`：`*.py` 使用 UTF-8、LF、4 空格缩进。
- 函数/类注释使用 docstring；模块级注释常包含 `@author` 与 `@changelog`。

### Git
- **每次修改代码或配置前，必须先执行 `git commit` 保存当前状态。**
- **修改完成后，立即执行 `git commit` 记录变更。**
- Commit message 使用中文，示例：
  - `git commit -m "调整 MANNING 参数从 0.05 到 0.08"`
  - `git commit -m "修复 IKW_IF 中 macropore flow 的流速计算"`
- **模块替换前后必须提交**：
  ```bash
  git commit -m "Before replacing CH_DW with IKW_CH"
  # 修改 config.fig
  git commit -m "Replace CH_DW with IKW_CH"
  ```

## Language & Communication
- **所有思考、标注和回复必须使用中文。**
- 代码注释、git commit message、文档等优先使用中文，除非项目已有明确英文规范。

## Security Considerations
- MongoDB 默认绑定 `127.0.0.1`，不对外暴露；生产环境请配置认证。
- 容器内无 systemd，禁止 `systemctl start mongod`；使用 `mongod --fork` 手动启动。
- 数据目录 `/workspace/seims-dev/mongo_data` 原属 Docker mongo UID 999，本地 mongodb 用户 UID 106，权限冲突时需 `chown -R 106:112` 或以 root 运行。
- 预处理脚本会操作 MongoDB 并写入 GridFS；运行前务必确认目标数据库与集合正确，避免覆盖其他流域数据。

---

## Non-discoverable Commands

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
- **不要**直接运行 `pip install -r seims/requirements.txt`；正确方式是通过 `conda env create -f seims/pyseims_env.yml` 创建环境。

---

## Landmines / Do-Not-Touch Areas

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

### 6. PARAMETERS_SPEC 必须包含 SUB_MODEL 字段
- **2026-05-05 关键发现**：C++ `DataCenterMongoDB::ReadCalibrateParametersInDB()` 查询 `PARAMETERS_SPEC` 时**硬编码同时匹配 `SUB_MODEL` 和 `TASK`**：
  ```cpp
  bson_t* b = BCON_NEW("SUB_MODEL", BCON_UTF8(model_cfgname_.c_str()),
                       "TASK", BCON_UTF8(task_name_.c_str()));
  ```
- **若某参数缺少 `SUB_MODEL` 字段，查询不会匹配**，该参数将回退到 `PARAMETERS` 集合的默认值，导致校准失效且极难排查。
- **案例**：`SingleRun` 的 `ANISOTROPY` 因缺少 `SUB_MODEL: "storm"`，实际使用默认值 15 而非校准值 32，导致 NSE 从 **0.7329 暴跌至 0.5784**，TTP 从 **8.75h 恶化到 84.75h**。
- **修复**：手动补全缺失字段：
  ```javascript
  db.PARAMETERS_SPEC.updateOne(
    {TASK: "SingleRun", NAME: "ANISOTROPY"},
    {$set: {SUB_MODEL: "storm"}}
  )
  ```
- **预防措施**：每次插入/更新 `PARAMETERS_SPEC` 时，务必显式包含 `SUB_MODEL: "storm"`（或当前 config name）。导入脚本若未设置该字段，需修复脚本。

---

## Task-specific Constraints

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
4. **运行模型前必须确认数据正确性**：
   - `PARAMETERS_SPEC.TASK` 必须与模型运行时的 task name 一致（默认 `SingleRun`）。
   - 检查 GridFS 关键字段无异常值：`0_POROSITY` 无 0 或负数、`0_FIELDCAP` 无 0、`0_SOILDEPTH` 无 0、`0_CLAY`/`0_SAND` 无 -9999。
   - 检查 `SOILLOOKUP` 集合是否为当前流域的正确数据（Andrews Forest 应为 SSURGO MUKEYs，而非 youwuzhen 的 231xxxxx 编码）。
   - 若刚修复过土壤/地形数据，确认已重新编译 C++ 模型（`make seims_omp`）。
5. 运行模型（见上方【运行时间】警告，务必后台运行并等待完成）。
6. 用 `seims/agent/tools/af_evaluate.py` 评估（自动识别最新 OUTPUT）。
7. 若 benchmark NSE < 0，先检查水文过程线形态与输入数据完整性 — **数据损坏无法通过 NSGA-II 修复**。

### Andrews Forest storm-specific parameters（latest, 2026-05-05）
| 参数 | 推荐值 | 说明 |
|------|--------|------|
| ANISOTROPY | 32 | 水平/垂直饱和导水率比，控制壤中流速 |
| CH_N | 0.85 | 河道曼宁系数，影响峰现时间（存在阈值行为） |
| Conductivity | 15 mm/h | HJ Andrews 火山灰土壤表层 Ks > 1000 mm/h，15 为等效剖面值 |
| FAST_RATIO | 1.00 | 优先流比例， moisture-scaled bypass 的上限 |
| FC_ADJUST | 1 | 田间持水量调整系数 |
| GW0 | 0.5 | 初始地下水储量（mm 或相对值，视模块实现） |
| KG | 0.1 | 地下水消退系数（1/day） |
| KI | 0.007 | 壤中流传输系数 |
| MACROPORE_FACTOR | 21 | 大孔隙流因子 |
| MANNING | 0.03 | 坡面曼宁系数（已下调以匹配洪峰） |
| MOIST_IN | 0.58 | 初始土壤含水率（相对田间持水量） |
| OL_SPEED_FACTOR | 0.5 | 坡面流速加速因子 |
- `0_SLOPE` 单位：**tan(slope)**（drop/distance），非角度或弧度。`IKW_CH` 通过 `IKW_OL` 输出获得弧度坡度，故 `0_SLOPE` 主要用于 `IKW_IF` 和 `PI_MCS`。
- **当前最佳结果**：NSE = **0.7329**, TTP = **8.75 h**, PBIAS = **-4.42%**。

---

## Effect Evaluation Criteria
- 每次参数调整或代码修改后，必须运行模型并计算：
  - **NSE**：目标 > 0.5（良好），> 0.75（优秀）
  - **PBIAS**：目标 |PBIAS| < 15%
  - **PeakError**：目标 < 20%
  - **TimeToPeakError**：目标 < 12h（AF 流域物理响应约 16h）
- **模型运行时间**：完整模型运行约 5–7 分钟（子时间步=2）或更久，**前台 300 秒限制不适用**。请使用 `run_in_background=true` + `timeout=7200` 后台运行，等待完成后再评估。
- **每次实验结果必须保存到 `/workspace/SEIMS/challenges/<描述>/`**（无论成败）：包含 `Q.txt`、`evaluation_report.md`、`hydrograph_comparison.png`、`param.cali`。命名示例：`challenges/SUBSTEP2_KG03_GW10/`。

## Research Strategy
- 以下情况**优先使用网络搜索**：
  - 模块物理机制不确定（如 SNO_SP 参数设置）
  - 数值方法有疑惑（如扩散波 vs 运动波适用条件）
  - 流域水文特征需文献支持（如 Andrews Forest rain-on-snow 机制）
  - 代码行为与预期不符，且无法从现有代码推断
- 搜索后关键结论写入 `findings.md`，引用来源记入 `knowledge/SEIMS_Storm_Model_Adjustments.md`。

---

## Parallel Parameter Scanning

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

---

## Parallel Calibration Scan Lessons Learned

### 2026-05-01 Parallel Scan Findings
- **Output directory location**: When using `-task <taskname>`, model outputs are created under `storm/OUTPUT_D8_DOWNUP-<taskname>--/`, NOT under the model root directory. The `MainSEIMS.output_name` property returns the directory name, but the actual path requires prepending `storm/` (or the config name subdirectory).
- **FILE_OUT_SPEC required for task outputs**: Each new task_name must have corresponding FILE_OUT_SPEC entries copied from SingleRun, otherwise the model falls back to SingleRun and outputs to the default directory.
- **af_evaluate.py argument parsing**: The script auto-detects the latest OUTPUT directory when called with < 4 arguments. To evaluate a specific directory, you MUST pass 4 arguments: `python3 af_evaluate.py <Q.txt> <observed.csv> <station_id> <outdir>`.
- **PARAMETERS_SPEC field names**: The collection uses `TASK` (not `task_name`) and `SUB_MODEL` (not `configname`). `ImportCalibratedParameters()` works correctly, but querying with wrong field names leads to confusion.
- **KI × FAST_RATIO scan results**:
  - KI controls peak magnitude but degrades NSE when increased above 0.01.
  - FAST_RATIO improves peak match (e.g., FR=0.95 brings PeakError to -5.5%) but catastrophically degrades NSE (to 0.096) and PBIAS.
  - Best NSE found: KI=0.03 + FAST_RATIO=0.6 (NSE=0.423), still far below 0.5 target.
  - Peak timing (~59h lag) is completely insensitive to both KI and FAST_RATIO.
- **Conclusion from 16-combination scan**: The 59h peak timing lag is a structural issue in subsurface routing (IKW_IF/GW_RSVR) that cannot be fixed by KI or FAST_RATIO alone. ANISOTROPY, MACROPORE_FACTOR, or GW0/KG combinations should be tested next.
