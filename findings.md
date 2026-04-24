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
- **降雨 vs 流量时间线**:
  - 降雨峰值: 2015-02-02 05:40 (19.44 mm/5min)
  - 观测流量峰值: 2015-02-07 15:00 (10.45 m³/s) — 延迟 5 天
  - 模拟流量峰值: 2015-02-09 15:20 (46.18 m³/s) — 延迟 7 天
- **初步分析**:
  1. PBIAS 仅 -11.6%，说明总水量接近，但时序分配严重错误。
  2. 模拟峰值不仅时间偏移 2 天，幅度也高估 3.4 倍。
  3. R²≈0 暗示模拟和观测的流量过程线形状完全不同。
  4. 可能原因：初始土壤湿度（MOIST_IN=0.90）、Manning（0.05）、Conductivity（2.0）等参数不当；或模型结构（如地下水模块 GW_RSVR 的响应时间）不匹配。
- **状态**: 🔴 待解决 — 需启动 Phase 5 调参

## Finding-004: OpenMP 线程失控
- **日期**: 2026-04-24
- **细节**: 80 核机器上 `-thread 4` 未限制 OpenMP 线程，导致使用 80 线程、CPU 时间膨胀 ~20 倍。
- **缓解**: 在 RunModelTool 中注入 `OMP_NUM_THREADS` 环境变量。
- **状态**: 🟡 待修复

## Finding-005: GridFS INT32 vs DOUBLE 不一致
- **日期**: 2026-04-24
- **细节**: `0_SOILLAYERS` GridFS 元数据标记为 DOUBLE，但逻辑上应为整型。当前 `IntRaster::Init` 能正确读取和转换，无运行时错误。
- **状态**: 🟢 已知，无阻塞

## Finding-006: Sim STARTTIME too late causes 48h peak offset
- **Date**: 2026-04-24
- **Detail**: file.in STARTTIME=2015-02-05 07:00 misses pre-storm rainfall (Feb 1-5: ~57mm). Observed peak is on Feb 7 (response to Feb 2 rain), but sim starts Feb 5, so initial soil moisture and groundwater conditions are incorrect. This explains the 48h TTP error. Peak magnitude error (342%) may be caused by MANNING=0.05 (too low for forest) and/or MOIST_IN=0.90 (near-saturation).
- **Status**: 🔴

## Finding-007: Finding-007
- **Date**: 2026-04-24
- **Detail**: 方案A1结果：延长预热期（STARTTIME从Feb5提前到Feb1）导致峰值时间进一步推迟（48h→151h），峰值幅度增加（342%→374%）。前期降雨使土壤更饱和，径流响应更慢更强。NSE从-6.56改善至-3.90，但过程线形状恶化。
- **Status**: 🟡
