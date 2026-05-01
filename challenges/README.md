# Andrews Forest Storm 模式参数校准实验汇总

> 流域：demo_AndrewsForest30m_model（64 km², 30m 分辨率）
> 时段：2015-02-01 ~ 2015-02-16
> 观测峰值：2015-02-07 15:00, 10.45 m³/s
> 当前基准：**NSE = 0.4631**（BEST_FINAL_NSE0463，验证于 2026-05-01）

---

## 最佳结果总表（按 NSE 降序）

| 实验名 | NSE | PBIAS | PeakError | TimeToPeakError | 关键参数特征 |
|--------|-----|-------|-----------|-----------------|--------------|
| BEST_MOIST0578_FR09265 | 0.4957 | +1.12% | -16.09% | **66.83 h** | MOIST=0.58, FR=0.9, CH_N=0.05 |
| BEST_FINAL_MOIST05781_FR09375 | 0.4920 | +0.99% | -17.07% | **67.50 h** | MOIST=0.5781, FR=0.9375 |
| BEST_MOIST0578_FR0935 | 0.4919 | +1.25% | -18.06% | **67.50 h** | MOIST=0.58, FR=0.9 |
| BEST_MOIST058_LINEARSCALE | 0.4737 | +1.47% | -26.45% | **67.50 h** | MOIST=0.4, FR=0.9 |
| **BEST_FINAL_NSE0463** | **0.4626** | **+0.56%** | **-14.20%** | **7.83 h** | **当前基准，TTP 最优** |
| BEST_MANNING0.03_CHN0.12 | 0.4044 | +2.94% | -10.10% | 9.08 h | MANNING=0.03, CH_N=0.12 |
| BEST_MACROPORE12_MOIST0597_GW05_KG10 | 0.3911 | -11.82% | -19.18% | 5.67 h | MACROPORE=12, MOIST=0.597 |
| BEST_SOILFIX_MOIST075_FR070 | 0.3905 | +3.77% | +10.47% | 6.08 h | MOIST=0.75, FR=0.7 |
| BEST_SOILFIX_WITH_GW0FIX | 0.3905 | +3.77% | +10.47% | 6.08 h | 同上，GW0 修复后 |
| BEST_MACROPORE12_MOIST0597 | 0.3796 | -12.47% | -18.77% | 5.67 h | MACROPORE=12, MOIST=0.597 |
| BEST_COMBINED_S1.0_M0.0 | 0.3600 | -3.85% | -39.43% | 68.33 h | 组合扫描基准 |
| BEST_KI0.0010 | 0.3600 | -3.85% | -39.43% | 68.33 h | KI=0.001 |
| BEST_M0.61_DOWNUP | 0.3543 | -4.08% | -39.47% | 68.33 h | MOIST=0.61 |
| BEST_R1_MANNING0.010 | 0.3516 | -4.12% | -39.82% | 69.00 h | MANNING=0.01 |
| BEST_DEEP_PERC_MOIST0597 | 0.2981 | -12.54% | -35.29% | 6.58 h | DEEP_PERC 实验 |
| BEST_SCAN_M0.60_F0.3_A15 | 0.1985 | -16.58% | -33.03% | 68.50 h | 早期扫描 |
| BEST_MOIST065_PEAK_PERFECT_VOL70 | -2.4632 | -70.64% | -1.14% | 6.17 h | 体积严重高估 |

> **关键观察**：存在明显的 **NSE ↔ TimeToPeakError 权衡**。TTP < 10h 的实验（高 FAST_RATIO、高 MOIST_IN）NSE 普遍 < 0.41；NSE > 0.49 的实验（低 MOIST_IN ~0.58）TTP 高达 66h。当前基准 BEST_FINAL_NSE0463 是唯一同时达到 NSE>0.46 且 TTP<8h 的组合。

---

## 关键发现时间线

### 2026-04-25 — 坡度数据损坏修复
- **问题**：旧 `0_SLOPE` GridFS 严重损坏，平均坡度 0.0011 rad（中位数 0，99.7% cell < 0.01）
- **修复**：从 DEM 重新计算坡度并导入 GridFS
- **效果**：`TimeToPeakError` 从 **220 h 改善到约 65 h**

### 2026-04-26 — MOIST_IN + FAST_RATIO 组合扫描
- **发现**：MOIST_IN 从 0.95 → 0.58 大幅降低基流，FAST_RATIO 从 0.5 → 0.9 加速洪峰响应
- **效果**：NSE 从负值提升到 0.328 → 0.463

### 2026-04-27 — CH_N + MANNING 扫描
- **发现**：MANNING=0.03 配合 CH_N=0.12 可在保持 TTP 优良（~9h）的同时获得 NSE≈0.40
- **效果**：峰现时间大幅改善，但峰值低估 10%

### 2026-04-28 — mongoc_cursor_more 废弃修复
- **问题**：`mongoc_cursor_more()` 对已 exhausted cursor 恒返回 false，导致 VC 参数完全不加载
- **修复**：全部改为 `while (mongoc_cursor_next(cursor, &info))`
- **效果**：此前所有 VC 参数（FAST_RATIO、ANISOTROPY 等）完全未生效！修复后参数才真正起作用

### 2026-04-30 — 并行参数扫描基础设施
- **实现**：16 进程并行扫描，每进程独立 task 和输出目录
- **教训**：`base_params` 必须包含所有 SingleRun 覆盖参数，否则并行结果与串行基准不一致

### 2026-05-01 — MongoDB 重建 + FILE_OUT_SPEC segfault 修复
- **灾难**：MongoDB WiredTiger 损坏（checksum mismatch, WT_PANIC）
- **重建**：从 preprocess 脚本重新导入全部数据
- **陷阱**：重建后 PARAMETERS 表仅 200+ 条，缺失 terrain/soil 参数 → 模块初始化失败
- **修复**：补充 `spatial_raster_to_mongodb` 和 `model_initial_outputs` 导入
- **新问题**：FILE_OUT_SPEC 存在时触发 C++ use-after-free segfault
- **C++ 修复**：`DataCenterMongoDB::GetSelectedFileOutVector()` 中延迟 `bson_destroy(b)` 到函数末尾
- **验证**：NSE = 0.4631，与损坏前 0.4626 一致

---

## 参数演进趋势

### 对 NSE 影响最大的参数（按敏感度排序）

| 参数 | 有效范围 | 当前最佳值 | 影响说明 |
|------|----------|-----------|----------|
| MOIST_IN | 0.58 ~ 0.85 | 0.61 | 控制初始土壤水分，**指数级影响**入渗能力和基流大小 |
| FAST_RATIO | 0.3 ~ 0.9375 | 0.89 | 控制壤中流直接旁通比例，高值加速洪峰、降低 TTP |
| MANNING | 0.01 ~ 0.15 | 0.03 | 控制坡面流汇流速度，低值加速峰值、降低 TTP |
| CH_N | 0.03 ~ 0.20 | 0.18 | 控制河道曼宁系数，低值加速河道汇流 |
| KI | 0.001 ~ 0.05 | 0.007 | 控制 IKW_IF 壤中流速，但效果被 FAST_RATIO 掩盖 |
| CONDUCTIVITY | 15 ~ 100 | 66 | 影响达西流，高值增加壤中流 |
| MACROPORE_FACTOR | 0 ~ 21 | 21 | 增强火山灰土壤 macropore 流 |
| GW0 | 0.5 ~ 80 | 0.5 | 初始地下水储量，影响基流起始水平 |
| KG | 0.1 ~ 1.0 | 0.1 | 地下水消退系数 |

### 核心矛盾

**TTP 优化与 NSE 优化方向相反**：
- 要降低 TTP（峰现提前）：需要高 FAST_RATIO + 高 MOIST_IN + 低 MANNING → 产生过早洪峰，体积匹配差
- 要提高 NSE（整体拟合）：需要低 MOIST_IN + 适中 FAST_RATIO → 基流降低、过程线形状改善，但峰现严重滞后

当前基准 `BEST_FINAL_NSE0463` 的折衷方案：
- MOIST_IN=0.61（中等偏低，平衡基流和滞后）
- FAST_RATIO=0.89（高，加速洪峰响应）
- MANNING=0.03（低，加速汇流）
- CH_N=0.18（中等，不过快）
- KI=0.007（极低，压制达西壤中流）
- MACROPORE_FACTOR=21（高，利用 macropore 优势流）

---

## 文件说明

每个 `BEST_*` 目录包含：
- `param.cali` — 校准参数集
- `Q.txt` — 模拟流量过程线
- `evaluation_report.md` — 评估报告（NSE、PBIAS、PeakError、TTP 等）
- `hydrograph_comparison.png` — 模拟 vs 观测水文过程线对比图
- `metrics.json` — 部分目录包含结构化指标数据
