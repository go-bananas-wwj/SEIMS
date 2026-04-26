# SEIMS Andrews Forest 模型改进计划

> 生成时间：2026-04-25
> 目标：修复可视化问题、总结知识库、提升模型模拟效果（特别是峰现时间精度和 NSE）

---

## 一、现状诊断

### 1.1 当前最佳模拟结果
| 指标 | 数值 | 评价 |
|------|------|------|
| 洪峰误差 | **-2.17%** | 优秀（模拟 10.22 vs 观测 10.45 m³/s） |
| PBIAS | **+4.90%** | 良好 |
| NSE | **-0.33** | 不满意（过程线整体形状不匹配） |
| 峰现时间误差 | **56.3 h** | 较差（模拟 2/9 23:20 vs 观测 2/7 15:00） |

**核心矛盾**：洪峰高度几乎完美匹配，但峰现时间严重滞后约 **2.3 天**，导致 NSE 为负数。

### 1.2 已确认的根本问题

#### A. 评估脚本缺陷
1. **中文字体显示失败**：`af_evaluate.py` 中 `plt.rcParams['font.family'] = _fp.get_name()` 仅设置默认字体族，但 `ax.text()` 的 `family="monospace"` 会覆盖该设置，且 matplotlib 对 TTC 集合字体的子集（JP/SC/TC）解析不稳定，导致中文全部回退为 DejaVu Sans（方块）。
2. **缺少降雨和多分量可视化**：当前仅绘制 Q_sim vs Q_obs 双轴图，无法诊断峰现时间滞后的原因是降雨输入偏移、地表径流不足、还是地下水延迟。

#### B. 模型参数生效机制被忽视
- **C++ 模型 `seims_omp` 不读取 `param.cali` 文件**，而是从 MongoDB `PARAMETERS_SPEC` 集合读取校准参数。
- 之前多次修改 `param.cali` 后未导入 MongoDB，导致前两次运行实际使用的是旧参数。
- **修复**：每次修改 `param.cali` 后必须调用 `MainSEIMS.ImportCalibratedParameters()` 导入。

#### C. 峰现时间滞后 56h 的深层原因（待验证）

经过系统参数寻优（MANNING 0.04~0.15 × Conductivity 2.0~8.0 × GW0 50~500），峰现时间误差始终维持在 **55~56h**，几乎不受参数影响。这表明延迟是**结构性/代码级**问题，而非参数问题。

**候选根因（按可能性排序）**：

| # | 候选根因 | 证据/推理 | 验证方法 |
|---|---------|----------|----------|
| 1 | **地下水模块 GW_RSVR 响应过慢** | Kg=0.02/day 对 300s 步长仅相当于每步 0.007% 出流；模拟洪峰日（2/7）流量仅 3.5 m³/s，远低于观测 10.45，说明洪峰主要由慢速地下水/壤中流贡献 | 检查 GW_RSVR 出流方程，尝试 Kg=0.1~0.5 |
| 2 | **壤中流 IKW_IF 汇流速度被低估** | 模块耗时 171s（最长），可能使用了过慢的流速公式或过大的有效 MANNING | 检查 IKW_IF.cpp 中流速计算是否使用了坡面 MANNING（0.05）而不是土壤内部传导参数 |
| 3 | **降水输入存在时间偏移** | 无法直接确认 MongoDB 中 P 数据的时间戳是否与观测一致（DATA_VALUES 用 UTCDATETIME） | 提取降雨时间序列，与观测洪峰做时滞相关分析 |
| 4 | **D8 + UPDOWN + 30m + 扩散波的固有延迟** | 网络文献显示 D8 在 30m 分辨率下对 ~60km² 流域的汇流延迟可能达到数十小时；SEIMS 的 UPDOWN 分层进一步增加了串行计算延迟 | 对比 DOWNUP 分层效果；查阅是否有 routing delay 校正参数 |
| 5 | **PI_MCS 降水转换可能 double-count** | 代码中 `m_pcp * dt/3600` 假设输入为 mm/h 强度，但需确认 MongoDB 中实际存储的单位 | 检查 DATA_VALUES 中 P 的最大值和累积总量，与观测事件总雨量对比 |
| 6 | **CH_DW 扩散波参数导致河道弥散过大** | DiffusiveWave 比 KinematicWave 多一个扩散项，可能在 30m 河道网格上产生过多数值弥散 | 尝试将 CH_DW 替换为 IKW_CH（运动波）或 MSK 方法 |

---

## 二、改进计划（分阶段）

### Phase 1：可视化与知识库修复（1~2 小时，低风险）

#### 1.1 修复评估脚本中文字体
- **修改文件**：`seims/agent/tools/af_evaluate.py`
- **修改内容**：
  - 不再依赖 `plt.rcParams['font.family']`
  - 为所有 `ax.set_title()`, `ax.set_xlabel()`, `ax.set_ylabel()`, `ax.text()`, `ax.legend()` 显式传入 `fontproperties=FontProperties(fname=_font_path)`
  - 移除 `ax.text(..., family="monospace")` 中的 `family` 参数
- **预期效果**：评估报告中的中文（流量、纳什效率、洪峰误差等）正确显示

#### 1.2 增强可视化：增加降雨柱图和多分量时间序列
- **修改文件**：`seims/agent/tools/af_evaluate.py`
- **新增内容**：
  - **子图 1（降雨+流量）**：顶部绘制 rainfall intensity（柱状图，倒置 y 轴），底部叠加 Q_obs（蓝线）和 Q_sim（红线）
  - **子图 2（径流分量）**：绘制 QS（地表径流）、QI（壤中流）、SBQG（地下径流）的时间序列，帮助诊断峰现时间滞后的来源
  - **子图 3（散点+回归）**：保留现有的 Q_sim vs Q_obs 散点图，增加 1:1 线和回归线
- **数据来源**：
  - 降雨从 MongoDB `demo_AndrewsForest30m_HydroClimate.DATA_VALUES` (TYPE='P') 读取
  - QS/QI/SBQG 从 `OUTPUT_*/QS.txt`, `QI.txt`, `SBQG.txt` 读取
- **预期效果**：可以直观判断是"降雨峰值偏移"、"地表径流缺失"还是"地下水延迟"导致的峰现时间误差

#### 1.3 更新知识库
- **修改文件**：`knowledge/SEIMS_Storm_Model_Adjustments.md`
- **新增章节**：
  - "10. Andrews Forest 参数校准记录（2026-04-25）"
    - param.cali 必须通过 Python `ImportCalibratedParameters()` 导入 MongoDB 才能生效
    - 系统寻优过程（9 组参数组合对比表）
    - 最佳参数：MANNING=0.05, Conductivity=3.8, GW0=100, Kg=0.02, MOIST_IN=0.80
    - 峰现时间滞后 56h 是模型结构性问题，非参数可解
  - "11. NaN 输出与数值稳定性"
    - Conductivity ≥ 5.0 + Kg ≤ 0.01 组合会导致 NaN（PERCO_DARCY 中 0/0 或 exp 溢出）
    - 安全边界：Conductivity ≤ 4.5, Kg ≥ 0.02

---

### Phase 2：模型代码诊断（2~4 小时，中风险）

#### 2.1 验证降水输入的时间与量级
- **任务**：提取 MongoDB `DATA_VALUES` 中 2015-02-01 ~ 2015-02-16 的 P 数据，计算：
  - 降雨峰值时间
  - 事件总雨量
  - 与观测洪峰的时间差（降雨峰值 → 洪峰 = 实际流域响应时间）
- **判断标准**：
  - 若降雨峰值在 2/5~2/6，而观测洪峰在 2/7，则实际响应时间为 1~2 天（合理）
  - 若降雨峰值在 2/7 上午，而模拟洪峰在 2/9，则延迟来自模型内部

#### 2.2 检查 GW_RSVR 地下水出流方程
- **目标文件**：`seims/src/seims_main/modules/hydrology/GW_RSVR/GWaterReservoir.cpp`
- **检查要点**：
  - 出流方程是否为 `Q_gw = Kg * Storage^alpha`？
  - alpha 是否为 1.0（线性水库）还是 <1.0（非线性）？
  - 地下水是否按子流域汇流后再进入河道？子流域间汇流是否有额外延迟？
- **潜在修改**：若发现地下水模块对暴雨事件响应过慢，可尝试：
  - 在 GW_RSVR 中增加一个"快速地下水"分量（类似 SWAT 的 shallow aquifer）
  - 或修改出流方程为 `Q_gw = Kg * Storage / dt`（按时间步长归一化）

#### 2.3 检查 IKW_IF 壤中流流速
- **目标文件**：`seims/src/seims_main/modules/hydrology/IKW_IF/InterFlow_IKW.cpp`
- **检查要点**：
  - 流速是否使用了 MANNING 参数？如果是，MANNING=0.05 对土壤内部水流可能过快，但代码中可能用了一个固定值或来自土壤参数的传导度
  - 是否存在 `m_dt` 相关的延迟累积？（如运动波需要多步迭代才能稳定）
  - 是否对坡度进行了限制（如最小坡度阈值）？低坡度网格可能导致极大延迟

#### 2.4 检查 CH_DW 扩散波参数
- **目标文件**：`seims/src/seims_main/modules/hydrology/CH_DW/DiffusiveWave.cpp`
- **检查要点**：
  - 扩散波方程中的 `c` 系数（波速）和 `d` 系数（扩散系数）的计算方式
  - 是否存在与 `m_dt` 相关的数值弥散？（扩散波在粗时间步长下会产生数值扩散）
  - 尝试将 `config.fig` 中的 `CH_DW` 替换为 `IKW_CH`（运动波）对比测试

#### 2.5 检查 PI_MCS 降水单位（再次确认）
- **目标文件**：`seims/src/seims_main/modules/hydrology/PI_MCS/Interception_MCS.cpp`
- **检查要点**：
  - 确认 `m_pcp[i] = m_pcp[i] * m_hilldt * 0.00027778 * cos(atan(m_slope[i]))` 的逻辑
  - 如果 MongoDB 中已经是 mm/timestep（累积量），则此转换会错误地将降水再除以 12
  - **验证**：计算 MongoDB 中 P 的累积总量，与已知事件雨量 232mm 对比

---

### Phase 3：结构性优化（4~8 小时，高风险/高回报）

#### 3.1 尝试替换河道汇流模块
- **方案 A**：将 `CH_DW`（扩散波）替换为 `IKW_CH`（运动波）
  - 运动波无扩散项，数值弥散更小，峰现时间可能提前
  - 风险：可能需要额外的渠道参数（底宽、边坡等）
- **方案 B**：尝试 `MSK_CH`（Muskingum 法）
  - Muskingum 法有明确的滞后参数 X 和 K，可以显式控制峰现时间
  - 风险：需要校准 X 和 K，对数据要求高

#### 3.2 尝试修改分层方法
- **当前**：UPDOWN（输出目录 `OUTPUT_D8_UPDOWN--`）
- **测试**：改为 DOWNUP（`lyr_mtd=1`）
  - SEIMS 文档指出 UPDOWN 和 DOWNUP 主要影响并行计算效率，但对河道汇流顺序可能有微妙影响
  - 风险：可能无显著效果

#### 3.3 增加降雨-径流时滞分析工具
- **新增脚本**：`seims/agent/tools/storm_event_analyzer.py`
- **功能**：
  - 自动识别暴雨事件中的降雨峰值、模拟洪峰、观测洪峰
  - 计算降雨-径流响应时间（lag time）
  - 绘制降雨-流量双轴图（类似 Hyetograph-Hydrograph）
  - 输出各径流分量（QS/QI/SBQG）的占比和延迟
- **用途**：帮助区分是"降雨输入问题"还是"汇流计算问题"

#### 3.4 参数敏感性分析（自动化的）
- **新增脚本**：`seims/agent/tools/auto_sensitivity.py`
- **功能**：
  - 自动修改 param.cali → 导入 MongoDB → 运行模型 → 评估 → 记录结果
  - 支持 Latin Hypercube Sampling 或 Morris 方法
  - 目标参数：MANNING, Conductivity, GW0, Kg, MOIST_IN, Depression（如果有）
  - 输出：参数-指标响应面（NSE, PeakError, TTPError 随参数变化）
- **用途**：确认峰现时间是否真的对参数不敏感（从而证明是代码/结构问题）

---

## 三、向用户提出的问题/需求

在正式执行之前，需要您确认或提供以下信息：

### 问题 1：峰现时间滞后的可接受范围
- 当前峰现时间误差 56h（约 2.3 天），对于 12 天暴雨事件和 ~60km² 森林流域，您认为：
  - **A**：必须尽量缩小到 <12h（可能需要修改模型代码或模块配置）
  - **B**：<24h 即可接受（可能通过调整 Kg/GW0 等参数实现）
  - **C**：当前水平已可接受，优先保证洪峰和水量精度

### 问题 2：模块替换意愿
- 是否同意尝试将河道汇流模块从 **CH_DW（扩散波）** 替换为 **IKW_CH（运动波）**？
  - 运动波计算更快、数值弥散更小，但需要验证是否需要额外的渠道几何参数
  - 如果替换后效果更差，可以回退

### 问题 3：数据验证
- 您是否知道 Andrews Forest 2015-02-01 ~ 02-16 期间降雨峰值的大致时间和量级？
  - 例如："降雨峰值在 2月5日，强度约 50 mm/h"
  - 这可以帮助我们验证 MongoDB 中的降水数据是否有时间偏移或单位错误

### 问题 4：长期改进方向
- 如果当前模块链（PI_MCS → SUR_SGA → DEP_FS → IKW_OL → IKW_IF → PERCO_DARCY → GW_RSVR → CH_DW）无法达到满意效果，您是否愿意：
  - 尝试添加**融雪模块**（SNO_SP）？（2月俄勒冈可能有雨夹雪）
  - 尝试添加**蓄满产流模块**替代 Green-Ampt？（森林流域蓄满产流可能更合适）

---

## 四、执行优先级建议

| 优先级 | 任务 | 预计时间 | 风险 | 效果 |
|--------|------|----------|------|------|
| P0 | 修复字体 + 增强可视化 | 1h | 低 | 高（诊断能力大幅提升） |
| P0 | 更新知识库 | 0.5h | 低 | 中 |
| P1 | 验证降水输入时间/量级 | 1h | 低 | 高（可能发现时间偏移） |
| P1 | 检查 GW_RSVR/IKW_IF/CH_DW 代码 | 2h | 中 | 高（可能发现代码级延迟源） |
| P2 | 尝试替换 CH_DW → IKW_CH | 2h | 中 | 高（可能消除数值弥散） |
| P2 | 开发 storm_event_analyzer.py | 2h | 低 | 中 |
| P3 | 参数敏感性自动化脚本 | 3h | 低 | 中 |
| P3 | 尝试融雪模块/蓄满产流 | 4h+ | 高 | 不确定 |

---

## 五、附录：Andrews Forest 流域水文特征（文献摘要）

- **流域面积**：~62.4 km²（Lookout Creek 流域）
- **气候**：温带雨林，年均降雨 ~2300 mm，冬季降水为主
- **地形**：陡峭（平均坡度 ~15°）， Cascade Range 西坡
- **洪峰响应**：小流域（<1 km²）响应极快；大流域洪峰由"channel routing and synchrony of flood peaks"决定（Perkins & Jones, in prep）
- **森林影响**：老林对洪峰有削减作用（interception、detention），但极端暴雨事件受森林影响较小
- **2月洪峰**：2015-02-07 洪峰 10.45 m³/s，对于 62.4 km² 的森林流域，这属于中等规模暴雨事件

> **关键洞察**：文献指出 Lookout Creek 的洪峰"much greater capacity to produce large flood peaks than any of the instrumented first and second-order subbasins"，说明**河道汇流同步性**是产生大洪峰的关键。如果模型中河道汇流存在系统性延迟（如扩散波数值弥散），会严重削弱子流域洪峰的同步叠加效应。

