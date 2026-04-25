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

---
*更新记录*
- 2026-04-25: 添加 Finding-004、005、006；更新 Finding-003 状态为过时。
