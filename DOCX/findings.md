# SEIMS Findings

## Finding-001: PI_MCS 坡度校正修正有效
- **日期**: 2026-04-24
- **细节**: 恢复原始 `m_pcp[i] = m_pcp[i] * m_hilldt * 0.0002777777777777778 * cos(atan(m_slope[i]))` 后，出口峰值从异常 1619 m³/s 降至 46.18 m³/s。
- **状态**: ✅ 已验证

## Finding-002: Q.txt 输出追加问题已修复
- **日期**: 2026-04-24
- **细节**: `PrintInfo.cpp:162` 使用 `std::ios::app` 导致旧运行数据残留。已改为 `std::ios::out`（truncate 模式）。
- **状态**: ✅ 已修复

## Finding-003: 模型拟合效果极差（关键阻塞）
- **日期**: 2026-04-24
- **指标**:
  - NSE = **-6.5624** (Unsatisfactory)
  - R² = **0.0075** (几乎无相关)
  - PBIAS = **-11.64%** (总体积接近)
  - PeakError = **342%** (模拟 46.18 vs 观测 10.45 m³/s)
  - TimeToPeakError = **48.33 h** (模拟峰值晚 2 天)
- **状态**: 已过时，见 Finding-004

## Finding-004: 0_SLOPE GridFS 数据严重损坏导致峰现时间滞后 220h
- **日期**: 2026-04-25
- **细节**:
  1. 旧 `0_SLOPE` 平均坡度 0.0011 rad（中位数 0，99.7% cell < 0.01），与实际平均 15° 严重不符。
  2. 从 DEM 重新计算坡度并写入 GridFS 后，模型报 `Load 0_SLOPE failed!`。
  3. **根本原因**: `MongoGridFs::GetFile()` 按 `metadata.INCLUDE_NODATA` 过滤文件，缺失该字段导致加载失败。
  4. 修复 `CELLSNUM=68406`（匹配有效 cell 数）和 `INCLUDE_NODATA: "FALSE"` 后，`0_SLOPE` 成功加载。
  5. `0_SLOPE` 正确单位是 **tan(slope)**（drop/distance），而非弧度值。
- **修复后指标**（坡度修复 + IKW_CH 替换 CH_DW + 坡度下限保护）:
  - NSE = **-115.43**
  - PBIAS = **-396.9%** (严重高估总体积)
  - PeakError = **+942.1%** (模拟 108.89 vs 观测 10.45 m³/s)
  - TimeToPeakError = **65.25 h** (从 220h 大幅改善)
- **分析**:
  - TimeToPeakError 从 220h → 65h，证明坡度数据损坏是峰现滞后的首要原因。
  - 但峰值和总体积严重高估，说明 `IKW_IF` 壤中流的坡度输入从旧 `Max(0.0011, 0.01)=0.01` 增加到新 `0.405`，流量增加约 40 倍。
  - HJ Andrews 火山灰土壤饱和水力传导度 >1000 mm/h（文献），但 `IKW_IF` 使用垂直 `ks` 近似水平流，可能高估了壤中流。
- **状态**: ✅ 坡度数据已修复，参数调整中

## Finding-005: HJ Andrews 土壤水力传导度文献值
- **日期**: 2026-04-25
- **来源**: andrewsforest.oregonstate.edu/pubs/pdf/pub4972.pdf
- **细节**:
  - HJ Andrews Experimental Forest（Western Cascades）土壤水力传导度 **>1000 mm/h**。
  - 孔隙度 **>65%**。
  - 2 月洪水多为 **rain-on-snow** 事件。
  - 当前 `Conductivity=1.5 mm/h` 严重低估，已调整为 **15 mm/h**（有效剖面值）。
- **状态**: 已应用至参数调整

## Finding-006: GridFS `INCLUDE_NODATA` 元数据是加载必要条件
- **日期**: 2026-04-25
- **细节**:
  - `ccgl/src/db_mongoc.cpp:318-319`: `GetFile()` 构造 BSON filter 为 `{"filename": "...", "metadata.INCLUDE_NODATA": "..."}`。
  - `DataCenterMongoDB::ReadRasterData` 总是传入 `HEADER_INC_NODATA: "FALSE"`。
  - 因此任何被 `ReadRasterData` 加载的 GridFS 文件，元数据必须包含 `INCLUDE_NODATA: "FALSE"`（或 `"TRUE"`）。
  - `0_MANNING`、`0_CONDUCTIVITY` 等现有文件均含此字段；新写入的文件必须显式添加。
- **状态**: ✅ 已记录至 AGENTS.md

## Finding-007: rain-on-snow 是 HJ Andrews 2 月洪水的核心机制
- **日期**: 2026-04-26
- **来源**:
  - Jones, J.A. & Perkins, R.M. (2010). *Extreme flood sensitivity to snow and forest harvest, western Cascades, Oregon*. WRR 46, W12512. DOI: 10.1029/2009WR008632
  - Jennings, K. & Jones, J.A. *Precipitation-snowmelt timing and snowmelt augmentation of large peak flow events, western Cascades, Oregon* (pub4911)
  - Mazurkiewicz, A.B. et al. (2008). *Assessing the controls of the snow energy balance and water available for runoff in a rain-on-snow environment*. J. Hydrology 354, 1-14.
- **关键结论**:
  1. rain-on-snow 事件比纯降雨事件多输送 **75% 的水到土壤** (Jones & Perkins 2010)。
  2. 在大型流域，>10 年一遇的 rain-on-snow 洪峰几乎是纯降雨洪峰的 **两倍**。
  3. 洪峰大小**与降水速率无关**，而与 10 天累计降水 + 净雪层出流有关 (Jennings & Jones)。
  4. Andrews Forest 所有大型洪水均发生在 **11 月底至 2 月底**，且几乎全部为 rain-on-snow 事件。
  5. 尽管 rain-on-snow 融雪只占年融雪的 10-20%，但每次事件的瞬时贡献可非常巨大。
- **对模型的影响**:
  - 当前 storm 配置**缺失融雪模块 (SNO_SP)**，无法模拟 rain-on-snow 过程。
  - 2015-02-07 的洪水事件（观测峰值 10.45 m³/s）几乎肯定是 rain-on-snow 事件。
  - 缺失融雪意味着模型缺少一个潜在的巨大水量来源，但当前 PBIAS=-64%（水量高估）表明地下水退水过快/过多是更直接的问题。
- **状态**: ⚠️ 结构性限制已识别

## Finding-008: 单 CPU 与多线程结果完全一致
- **日期**: 2026-04-26
- **细节**: 修复代码 bug 后，使用 `OMP_NUM_THREADS=1` 运行基准参数（C=10, GW0=80, KG=0.1），结果与之前多线程运行完全一致（NSE=-1.99, TTP=+5.58h）。
- **结论**: OpenMP 多线程未引入非确定性误差，之前所有调参结论可靠。
- **状态**: ✅ 已验证

## Finding-009: GW0=80 是维持 TTP 的必要条件
- **日期**: 2026-04-26
- **细节**:
  - GW0=80, KG=0.1 → TTP = +5.58h
  - GW0=60, KG=0.15 → TTP = +66.75h
  - 降低 GW0 或提高 KG 会严重破坏 fast_ratio 改善的峰现时间。
- **推论**: fast_ratio 的快速响应机制依赖较高的地下水初始储量来"垫高"基流水平。
- **状态**: ✅ 已验证

## Finding-010: 代码审查发现 4 个 Critical bug
- **日期**: 2026-04-26
- **细节**:
  1. **GW_RSVR 水质量不守恒**: `m_storageMax` 截断导致超出水量凭空消失。已修复为强制溢出基流。
  2. **GW_RSVR 数组越界**: `VAR_SBGS` 输出 `*n = m_nCells` 但 `m_storage` 大小为 `m_nReaches+1`。已修复。
  3. **IKW_IF poreIndex 除零**: `m_poreIndex=0` 时 `CalPow(..., inf)` 产生 NaN。已添加保护。
  4. **PERCO_DARCY poreIndex 除零 + 内存泄漏**: 同上除零问题；析构函数 `== NULL` 条件写反导致内存泄漏。均已修复。
- **状态**: ✅ 已修复并重新编译

---
*更新记录*
- 2026-04-26: 添加 Finding-007~010；完成文献调研、代码审查、单 CPU 验证。
- 2026-04-25: 添加 Finding-004、005、006；更新 Finding-003 状态为过时。
