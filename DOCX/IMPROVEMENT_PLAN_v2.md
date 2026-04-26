# SEIMS Andrews Forest 模型改进计划 v2

> 更新日期：2026-04-25
> 基于用户反馈和网络文献调研的修订版

---

## 一、关键发现（文献调研 + 代码分析）

### 1.1 区域确认
- **项目数据确认**：`hja_be_clip.tif`（H.J. Andrews Basin East clip）、`outlets.shp`、5 个子流域（subbasin_1~5）完全匹配
- **真实流域**：H.J. Andrews Experimental Forest, **Lookout Creek**, **64 km²**, Oregon Cascade Range 西坡
- **高程**：430 ~ 1630 m（71% 面积在 >800m 季节性雪带）

### 1.2 2015-02-07 事件的物理特征（文献证据）

**关键文献发现**：

| 特征 | 文献描述 | 对模型的启示 |
|------|---------|-------------|
| **洪水响应时间** | 1996-02-07 类似事件：降雨峰值（2/6 19:00, 9.7 mm/h）→ 洪峰（2/7 11:00）= **仅 16 小时** | 当前模拟延迟 **56 小时**，比物理现实多出 **~40 小时**，这**不可能是正常模型误差**，一定是代码级错误 |
| **产流机制** | "Overland flow does not occur except on roads... Soils are highly porous... infiltration rates >1 m/h" | 地表径流（QS）应接近零，径流主要由**快速壤中流**（macropore flow）和**地下水**贡献 |
| **事件类型** | "Large floods at Andrews Forest **typically occur during rain-on-snow conditions**" (Jones & Perkins, in prep.) | **当前模型无融雪模块**，缺少一个重要径流来源（融雪贡献 2-4 mm/h） |
| **壤中流速度** | 高渗透性火山灰土壤，暴雨期间 macropore flow 快速响应 | IKW_IF 模块如果按基质流（Darcy）计算，会严重低估壤中流传导速度 |

### 1.3 峰现时间 56h 滞后的根因分析（更新版）

**用户问题**："为什么有时间误差？讲道理不应该有。"

**回答**：您说得对。对于 64 km² 的森林流域，从降雨峰值到洪峰的物理响应时间应为 **数小时到 1 天**（文献中 1996 年事件为 16 小时）。当前 56 小时的滞后是**代码缺陷**，不是正常误差。

**已排除的参数原因**：
- 测试了 MANNING 0.04~0.15、Conductivity 2.0~8.0、GW0 50~500 等 9 组参数
- 峰现时间误差始终固定在 **55~56h**，完全不受参数影响
- 结论：**这不是参数能解决的问题**

**最可能的代码缺陷（按优先级）**：

| 优先级 | 缺陷描述 | 证据 | 修复难度 |
|--------|---------|------|----------|
| **P0** | **IKW_IF 壤中流流速过慢** | AF 土壤 macropore flow 响应极快（<1天），但 IKW_IF 可能按基质流（Darcy）或坡面运动波计算，速度过慢 | 中（需改代码或换模块） |
| **P0** | **缺少融雪模块 SNO_SP** | 文献明确指出 AF 2 月洪水都是 rain-on-snow；融雪贡献 2-4 mm/h，与降雨同步发生，加速洪峰形成 | 中（需改 config.fig + file.in） |
| **P1** | **CH_DW 扩散波数值弥散** | 扩散波在 300s 时间步长下对 30m 河道网格可能产生过量数值弥散，平滑掉快速洪峰 | 中（替换为 IKW_CH 运动波） |
| **P1** | **GW_RSVR 子流域间传递延迟** | 5 个子流域各自独立计算地下水，上游出流汇入下游可能存在层级延迟 | 低（检查汇流逻辑） |
| **P2** | **降水输入时间偏移** | MongoDB 中 UTCDATETIME 与 LOCALDATETIME 有 8 小时时差（UTC+8），需确认模型使用哪个 | 低（验证即可） |

---

## 二、修订后的改进计划

### Phase 0：代码级紧急诊断（2~3 小时，最高优先级）

#### 0.1 检查 IKW_IF 壤中流流速公式
- **目标文件**：`seims/src/seims_main/modules/hydrology/IKW_IF/InterFlow_IKW.cpp`
- **诊断内容**：
  - 流速计算是否使用了 `MANNING` 参数？（MANNING=0.05 对坡面合适，但对土壤内部 macropore flow 可能不适用）
  - 是否使用了 `m_dt` 相关的多步迭代？（运动波需要满足 CFL 条件，可能内部有子时间步）
  - 是否有 `m_slope` 最小阈值限制？（低坡度网格可能导致流速趋于零）
- **潜在修复**：如果发现 IKW_IF 使用坡面 MANNING 计算壤中流速，可修改为使用 `Conductivity` 或独立的 macropore 传导参数

#### 0.2 检查并添加融雪模块 SNO_SP
- **目标**：修改 `storm/config.fig` 和 `storm/file.in`
- **添加位置**：在 PI_MCS 之后、SUR_SGA 之前添加：
  ```
  0 | Snow melt | Snowpeak Daily | SNO_SP
  ```
- **需要确认**：
  - 当前气象数据是否包含 TMAX/TMIN/SR（是，已有）
  - SNO_SP 是否需要额外的参数（如降雪温度阈值、融雪温度阈值等）
  - 数据库中是否有 SNOW 相关参数（需检查 PARAMETERS 集合）
- **物理意义**：2 月 AF 高海拔（>800m）有季节性积雪，rain-on-snow 期间融雪可贡献 2-4 mm/h 的额外径流，这对快速形成洪峰至关重要

#### 0.3 验证降水时间戳
- **检查内容**：MongoDB `DATA_VALUES` 中 `UTCDATETIME` vs `LOCALDATETIME`
  - 发现 `UTCOFFSET: 8`，即 UTC+8（北京时间）
  - 但 AF 位于 Oregon，实际时区是 UTC-8（太平洋标准时间）
  - **关键问题**：如果模型读取的是 `UTCDATETIME`（已存为 UTC+8），而观测数据也是 UTC，可能存在 8 小时或 16 小时的时间偏移！
- **验证方法**：对比降雨峰值时间与观测洪峰时间的物理合理性

### Phase 1：可视化与知识库修复（1~2 小时，低风险）
（同 v1 计划，略）

### Phase 2：模块替换与对比实验（3~4 小时，中风险）

#### 2.1 添加融雪模块后的基准运行
- 修改 config.fig → 添加 SNO_SP
- 重新编译（仅 SNO_SP 模块）
- 运行模型，对比有/无融雪的峰现时间和洪峰

#### 2.2 替换 CH_DW → IKW_CH
- **步骤**：
  1. 备份当前 `config.fig`（Git commit）
  2. 将 `9 | ChannelRouting | Diffusive wave | CH_DW` 改为 `9 | ChannelRouting | IKW method | IKW_CH`
  3. 检查 IKW_CH 是否需要额外的 reach 参数（底宽、边坡等）
  4. 运行对比实验
- **预期效果**：运动波无扩散项，数值弥散更小，峰现时间可能提前

#### 2.3 对比实验矩阵

| 实验编号 | 融雪 | 河道汇流 | 预期峰现时间 | 备注 |
|---------|------|----------|-------------|------|
| A（当前）| 无 | CH_DW 扩散波 | 56h | 基准 |
| B | 有 | CH_DW 扩散波 | ? | 检验融雪对峰现时间的影响 |
| C | 无 | IKW_CH 运动波 | ? | 检验扩散波弥散的影响 |
| D | 有 | IKW_CH 运动波 | ? | 最优组合 |

### Phase 3：长期代码修复（如果 Phase 2 未完全解决）

#### 3.1 修复 IKW_IF 壤中流速度
如果发现 IKW_IF 的流速计算确实过慢：
- **方案 A**：在 IKW_IF 中增加一个 macropore flow 分量（类似 SWAT 的 tile drain）
- **方案 B**：尝试用 `SSR_DA`（Darcy + Kinematic 壤中流）替代 `IKW_IF`

#### 3.2 修复时区问题
如果确认 MongoDB 中降水时间戳有 UTC+8 偏移：
- 修改预处理脚本或模型读取逻辑，统一使用 UTC 时间

---

## 三、向用户提出的确认问题

### 问题 1：融雪模块确认
> 文献明确指出 AF 的 2 月大洪水几乎都是 **rain-on-snow** 事件（降雨落在积雪上，融雪同步发生）。当前模型**没有融雪模块**。
- **您是否同意添加 SNO_SP（Snowpeak Daily）融雪模块？**
- 这需要在 config.fig 中插入新模块，并确认数据库中有降雪/融雪相关参数。

### 问题 2：模块替换的 Git 管理
> 您要求每次模块替换保存 Git 历史。
- **我的方案**：每次修改 config.fig 或替换模块前，执行 `git commit -m "Before replacing CH_DW with IKW_CH"`，修改后再执行 `git commit -m "Replace CH_DW with IKW_CH"`。这样您可以通过 `git diff` 查看每次变更细节，并通过 `git checkout` 回退。是否接受？

### 问题 3：如果时间偏移是主要原因
> 我发现 MongoDB 中的气象数据 `UTCDATETIME` 存储的是 UTC+8（北京时间），而 AF 实际位于 UTC-8（太平洋时间）。**如果模型内部没有正确处理时区，可能导致 8~16 小时的时间偏移**。
- 您是否知道原始气象数据预处理时是否做了时区转换？
- 如果这是问题根源，修复方法可能是修改预处理脚本或模型读取逻辑，您更倾向于哪种？

### 问题 4：关于 NSE 的目标
> 当前 NSE = -0.33。即使修复了峰现时间，如果过程线形状（涨水段/退水段）不匹配，NSE 可能仍然不高。
- **您对 NSE 的期望目标是多少？**（例如：>0.5 良好，>0.75 优秀）
- 这将决定我是否需要进一步调整 IKW_IF/GW_RSVR 的退水过程参数。

---

## 四、附录：文献引用

1. **Jones & Perkins (in prep.)** / **Swanson & Jones (2001, 2002)** - Geomorphology and Hydrology of the H.J. Andrews Experimental Forest. *确认流域面积 64 km²，rain-on-snow 是主要洪水机制，1996-02-07 事件响应时间 16h。*
2. **Harr (1981, 1986)** / **Marks et al. (1998)** - Rain-on-snow flood mechanisms at Andrews Forest. *融雪贡献 2-4 mm/h，土壤入渗率 >1 m/h，地表径流不发生。*
3. **Segura et al. (2019)** - Climate, Landforms, and Geology Affect Baseflow Sources in a Mountain Catchment. *2015 年 AF 降水和基流数据，确认高海拔季节性雪带。*
4. **Liangjun Zhu et al.** - SEIMS Documentation (https://lreis2415.github.io/SEIMS/). *SEIMS 模块说明，确认 SNO_SP、IKW_CH、CH_DW 等模块的存在和功能。*

