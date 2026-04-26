# SEIMS 项目总结文档

> 生成日期：2026-04-25
> 项目：SEIMS (Spatially Explicit Integrated Modeling System)
> 分支：`revise-fxy`
> 当前焦点：Andrews Forest 暴雨事件模型校准与峰现时间滞后问题诊断

---

## 一、已完成的工作

### 1. youwuzhen 流域模型完全修复（Linux 移植）
将 SEIMS 从 Windows 移植到 Linux 并完整跑通 `demo_youwuzhen30m_model` storm 事件模拟，涉及 **11 类问题、20+ 处代码修改**：

| 类别 | 问题 | 修复方式 |
|------|------|----------|
| C++ 编译 | `ImplicitKinematicWave.cpp` 指针与标量比较 | 修正数组索引访问 |
| 路径配置 | `preprocess.ini` 使用 Windows 路径 | 创建 `preprocess_linux.ini` |
| TauDEM | 二进制文件不在 PATH 中 | 动态添加 `build/seims/bin/taudem/src` 和 `src_ext` |
| pygeoc API | 0.3.1 版本 API 不兼容 | 修正参数传递和调用方式 |
| mask_rasterio | C++ 版产生全 NoData | 用 Python + GDAL 实现纯 Python 替代 |
| 索引越界 | `CN2` / `runoff coefficient` 计算崩溃 | 添加边界检查（`hg < 1 or hg > 4` 等） |
| 子进程 | `subprocess` 字符串命令触发 SIGHUP | 全部改为列表命令 |
| 符号链接 | `gpmetis`、`iuh` 等缺少可执行文件名 | 创建符号链接 |
| 缺失集合 | `FILE_OUT_SPEC`、`FILE_IN` 未创建 | 从其他数据库复制并修正 |
| 核心崩溃 | `std::bad_array_new_length`（土壤类型 200 缺失） | 在 `soil_properties_lookup.csv` 中添加类型 200 |
| 降雨单位 | 5min 降水 mm/5min 被当作 mm/h | 预处理脚本自动转换（`×3600/timestep`） |

**验证结果**：模型成功运行，Q 峰值从 ~0.05 提升至 **2.82 m³/s**（观测 2.65 m³/s），峰值时间和幅度均高度吻合。

### 2. Andrews Forest 新流域接入与基础修复
- 解压并整理 AF 数据到 `data/Andrews_Forest/demo_AndrewsForest30m_model`
- 修正所有 `.ini` 文件中的 Windows 路径为 Linux 路径
- **关键差异处理**：AF `pcp_Intensity_5min.csv` 值为 **mm/h（强度）**，不能 ×12；加入文件名启发式自动判断
- 修复 `FILE_OUT_SPEC` / `FILE_IN` 缺失集合问题
- 修复 `MANNING=0` 导致的数值灾难（改为 0.05）

### 3. 关键代码级修复（跨流域通用）

#### 3.1 MOIST_IN 初始化逻辑修正
- **问题**：`StormGreenAmpt::InitialOutputs()` 使用 `m_soilFC`（田间持水量）初始化，导致 `MOIST_IN=1.0` 时实际储水仅为孔隙度的 ~50%
- **修复**：改为使用 `m_soilPor`（孔隙度）初始化
- **效果**：土壤初始储水接近饱和，入渗能力显著下降，地表径流开始出现

#### 3.2 降雨数据单位转换修复
- **问题**：模型 `PI_MCS` STORM 模式的 slope correction 假设输入为 mm/h，但预处理脚本将 mm/5min 原样存入数据库
- **修复**：`db_import_precipitation.py` 自动判断 timestep < 3600s 时执行 `×3600/timestep` 转换；文件名含 `intensity` 时跳过转换
- **效果**：有效降雨从 ~4mm 恢复至 ~48.5mm

#### 3.3 NaN 输出级联修复
- **现象**：AF 模型运行后所有输出为 `-nan`
- **根因**：GridFS 中 `0_POROSITY=0.0` → PERCO_DARCY 除零为 NaN；`0_CLAY/0_SAND=-9999` → Green-Ampt `exp` 溢出为 `inf`
- **修复**：将 126,100 个 nodata 替换为安全值（Porosity=0.001, Clay/Sand=0.0）
- **效果**：输出恢复正常数值

### 4. 评估与可视化工具增强
- `af_evaluate.py` 本地化支持中文输出
- 修复 `PrintInfo.cpp` 使用 `std::ios::app` 导致旧运行数据残留的问题（改为 `std::ios::out`）
- 新增 `run_model_tool.py` 自动注入 `OMP_NUM_THREADS` 缓解 80 核机器线程失控问题
- 多图输出：`AF_model_output_2.5-2.16.png`、`hydrograph_comparison.png` 等

### 5. 参数校准基础设施修复
- **关键发现**：`seims_omp` **不读取** `param.cali` 文件，而是从 MongoDB `PARAMETERS_SPEC` 读取
- **修复**：每次修改 `param.cali` 后必须调用 `ImportCalibratedParameters()` 导入 MongoDB
- **系统寻优**：测试了 MANNING (0.04~0.15) × Conductivity (2.0~8.0) × GW0 (50~500) 共 9 组参数组合
- **当前最佳参数**：MANNING=0.05, Conductivity=3.8, GW0=100, Kg=0.02, MOIST_IN=0.80

---

## 二、遇到的关键问题与当前阻塞

### 🔴 阻塞 1：峰现时间严重滞后 56 小时（最核心）

| 指标 | 模拟值 | 观测值 | 误差 |
|------|--------|--------|------|
| 洪峰流量 | 10.22 m³/s | 10.45 m³/s | **-2.17%（优秀）** |
| 总水量 (PBIAS) | — | — | **+4.90%（良好）** |
| 峰现时间 | 2/9 23:20 | 2/7 15:00 | **56.3 h（严重）** |
| NSE | — | — | **-0.33（不满意）** |

**核心矛盾**：洪峰高度几乎完美匹配，但峰现时间滞后约 **2.3 天**，导致 NSE 为负数。

**已排除参数原因**：
- 系统测试 9 组参数组合，峰现时间误差始终固定在 **55~56h**，完全不受参数影响
- **结论：这不是参数能解决的问题，是模型结构性/代码级缺陷**

**文献证据**：
- H.J. Andrews Forest (Lookout Creek, 64 km²) 的物理响应时间应为 **数小时到 1 天**
- 1996-02-07 类似事件：降雨峰值（2/6 19:00）→ 洪峰（2/7 11:00）= **仅 16 小时**
- 当前 56 小时滞后比物理现实多出 **~40 小时**

**候选根因（按可能性排序）**：

| 优先级 | 缺陷描述 | 证据/推理 |
|--------|---------|----------|
| **P0** | **IKW_IF 壤中流流速过慢** | AF 土壤为高渗透性火山灰，macropore flow 响应极快（<1天），但 IKW_IF 可能按基质流（Darcy）或坡面运动波计算，速度过慢 |
| **P0** | **缺少融雪模块 SNO_SP** | 文献明确指出 AF 2 月大洪水几乎都是 **rain-on-snow** 事件；融雪可贡献 2-4 mm/h 额外径流，加速洪峰形成；当前模型完全无融雪模块 |
| **P1** | **CH_DW 扩散波数值弥散** | 扩散波在 300s 时间步长 × 30m 河道网格下可能产生过量数值弥散，平滑掉快速洪峰；运动波（IKW_CH）可能改善 |
| **P1** | **GW_RSVR 子流域间传递延迟** | 5 个子流域各自独立计算地下水，上游出流汇入下游可能存在层级延迟 |
| **P2** | **降水输入时区偏移** | MongoDB 中 `UTCDATETIME` 存储为 UTC+8（北京时间），但 AF 实际位于 UTC-8（太平洋时间），可能存在 8~16 小时偏移 |

### 🟡 阻塞 2：评估脚本可视化能力不足
- `af_evaluate.py` 中文字体显示失败（TTC 字体子集解析问题）
- 缺少降雨柱图和多分量时间序列（QS/QI/SBQG），无法诊断峰现时间滞后的来源
- 无法直观区分是"降雨偏移"、"地表径流缺失"还是"地下水延迟"

### 🟡 阻塞 3：NSE 持续为负
- 即使洪峰和水量接近观测，过程线整体形状不匹配导致 NSE < 0
- 需要修复峰现时间后才能进一步改善形状匹配

### 🟢 已知但未阻塞
- `0_SOILLAYERS` GridFS 元数据标记为 DOUBLE 但逻辑应为整型（当前能正确读取，无运行时错误）
- OpenMP 线程失控问题已通过环境变量缓解

---

## 三、下一步工作计划

### Phase 0：代码级紧急诊断（最高优先级，2~3 小时）

#### 0.1 检查 IKW_IF 壤中流流速公式
- **目标文件**：`seims/src/seims_main/modules/hydrology/IKW_IF/InterFlow_IKW.cpp`
- **诊断内容**：
  - 流速计算是否使用了 `MANNING` 参数？（MANNING=0.05 对坡面合适，但对土壤内部 macropore flow 可能不适用）
  - 是否使用了 `m_dt` 相关的多步迭代？（运动波需满足 CFL 条件）
  - 是否有 `m_slope` 最小阈值限制？（低坡度网格可能导致流速趋于零）
- **潜在修复**：如果发现 IKW_IF 使用坡面 MANNING 计算壤中流速，可修改为使用 `Conductivity` 或独立的 macropore 传导参数

#### 0.2 检查并添加融雪模块 SNO_SP
- **目标**：修改 `storm/config.fig` 和 `storm/file.in`
- **添加位置**：在 PI_MCS 之后、SUR_SGA 之前插入：
  ```
  0 | Snow melt | Snowpeak Daily | SNO_SP
  ```
- **需确认**：当前气象数据已包含 TMAX/TMIN/SR；需检查数据库中是否有 SNOW 相关参数
- **物理意义**：AF 高海拔（>800m，71% 面积）有季节性积雪，rain-on-snow 期间融雪贡献 2-4 mm/h 额外径流，对快速形成洪峰至关重要

#### 0.3 验证降水时间戳
- 检查 MongoDB `DATA_VALUES` 中 `UTCDATETIME` vs `LOCALDATETIME`
- 当前 `UTCOFFSET: 8`（UTC+8，北京时间），但 AF 实际为 UTC-8（太平洋时间）
- 若模型未正确处理时区，可能导致 **8~16 小时** 时间偏移

### Phase 1：可视化与知识库修复（1~2 小时，低风险）

#### 1.1 修复评估脚本中文字体
- **修改文件**：`seims/agent/tools/af_evaluate.py`
- 为所有 `ax.set_title()`, `ax.set_xlabel()`, `ax.set_ylabel()`, `ax.text()`, `ax.legend()` 显式传入 `fontproperties=FontProperties(fname=_font_path)`
- 移除 `ax.text(..., family="monospace")` 中的 `family` 参数

#### 1.2 增强可视化：增加降雨柱图和多分量时间序列
- **子图 1（降雨+流量）**：顶部 rainfall intensity（柱状图，倒置 y 轴），底部叠加 Q_obs（蓝线）和 Q_sim（红线）
- **子图 2（径流分量）**：绘制 QS（地表径流）、QI（壤中流）、SBQG（地下径流）时间序列
- **子图 3（散点+回归）**：保留 Q_sim vs Q_obs 散点图，增加 1:1 线和回归线
- **数据来源**：降雨从 MongoDB `DATA_VALUES` (TYPE='P') 读取；QS/QI/SBQG 从 `OUTPUT_*/QS.txt`, `QI.txt`, `SBQG.txt` 读取

#### 1.3 更新知识库
- 在 `knowledge/SEIMS_Storm_Model_Adjustments.md` 中新增：
  - Andrews Forest 参数校准记录（2026-04-25）
  - NaN 输出与数值稳定性（安全边界：Conductivity ≤ 4.5, Kg ≥ 0.02）

### Phase 2：模块替换与对比实验（3~4 小时，中风险）

#### 2.1 对比实验矩阵

| 实验编号 | 融雪 | 河道汇流 | 预期峰现时间 | 备注 |
|---------|------|----------|-------------|------|
| A（当前）| 无 | CH_DW 扩散波 | 56h | 基准 |
| B | 有 | CH_DW 扩散波 | ? | 检验融雪对峰现时间的影响 |
| C | 无 | IKW_CH 运动波 | ? | 检验扩散波弥散的影响 |
| D | 有 | IKW_CH 运动波 | ? | 最优组合 |

#### 2.2 替换 CH_DW → IKW_CH
- **步骤**：
  1. `git commit -m "Before replacing CH_DW with IKW_CH"`（按要求保存 Git 历史）
  2. 将 `config.fig` 中 `CH_DW` 改为 `IKW_CH`
  3. 检查是否需要额外 reach 参数（底宽、边坡等）
  4. 运行对比实验，再 `git commit`
- **预期效果**：运动波无扩散项，数值弥散更小，峰现时间可能提前

### Phase 3：长期代码修复（如果 Phase 2 未完全解决）

#### 3.1 修复 IKW_IF 壤中流速度
- **方案 A**：在 IKW_IF 中增加 macropore flow 分量（类似 SWAT 的 tile drain）
- **方案 B**：尝试用 `SSR_DA`（Darcy + Kinematic 壤中流）替代 `IKW_IF`

#### 3.2 修复时区问题
- 如果确认 MongoDB 中降水时间戳有 UTC+8 偏移：修改预处理脚本或模型读取逻辑，统一使用 UTC 时间

#### 3.3 增加自动化分析工具
- **storm_event_analyzer.py**：自动识别暴雨事件中的降雨峰值、模拟洪峰、观测洪峰，计算 lag time，绘制 Hyetograph-Hydrograph
- **auto_sensitivity.py**：自动修改 param.cali → 导入 MongoDB → 运行模型 → 评估 → 记录结果

---

## 四、向用户提出的待确认问题

1. **峰现时间滞后的可接受范围**：当前 56h 对于 12 天暴雨事件和 ~64 km² 森林流域，您希望缩小到 <12h、<24h，还是当前水平已可接受？
2. **融雪模块确认**：是否同意添加 `SNO_SP（Snowpeak Daily）` 融雪模块？
3. **模块替换的 Git 管理**：每次修改 config.fig 前 `git commit "Before replacing X with Y"`，修改后再 `git commit "Replace X with Y"`，是否接受？
4. **NSE 目标**：您对 NSE 的期望目标是多少？（例如 >0.5 良好，>0.75 优秀）

---

## 五、关键文件索引

| 文件 | 用途 |
|------|------|
| `AGENTS.md` | Agent 操作指南（含中文沟通偏好、MongoDB 生命周期、模型执行命令） |
| `IMPROVEMENT_PLAN.md` / `IMPROVEMENT_PLAN_v2.md` | Andrews Forest 模型改进计划（v1 和 v2 修订版） |
| `SEIMS_FIXES.md` | youwuzhen 模型 Linux 移植修复记录 |
| `SEIMS_USAGE.md` | SEIMS Linux 版使用文档 |
| `findings.md` | 研究发现日志（Finding-001 ~ Finding-007） |
| `.kimi/plan.md` | AF 校准改进计划（含根因分析和 Phase A/B/C） |
| `knowledge/SEIMS_Storm_Model_Adjustments.md` | 风暴模型调整记录（含 NaN 调试、MOIST_IN 修复、降雨单位修复） |
| `seims/agent/tools/af_evaluate.py` | 评估脚本（需修复字体和增强可视化） |
| `seims/agent/tools/run_model_tool.py` | 模型运行工具（含 OpenMP 线程控制） |
| `data/Andrews_Forest/demo_AndrewsForest30m_model/storm/config.fig` | 模块配置（需修改添加 SNO_SP 或替换 CH_DW） |
