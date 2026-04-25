# Andrews Forest Storm 模式调参日志

> 目标：|PBIAS| < 15% 优先，然后 NSE > 0.5
> 流域：demo_AndrewsForest30m_model
> 时段：2015-02-01 ~ 2015-02-16
> 观测峰值：2015-02-07 15:00, 10.45 m³/s

---

## Baseline（坡度修复 + 初始参数调整）

### 参数
```
MANNING=0.08
Conductivity=15
GW0=80
Kg=0.1
MOIST_IN=0.85
KI=1.0（默认值，未显式设置）
```

### 指标
- NSE = -285.77
- PBIAS = -700.8%（严重高估）
- PeakError = +360%
- TimeToPeakError = -38.4h（峰值提前）

### 问题诊断
1. **总体积高估 8 倍**：模拟基流从 2/5 07:00 开始就稳定在 17+ m³/s，观测基流仅 3.45 m³/s
2. **GW_RSVR 贡献很小**：计算表明地下水模块仅产生 ~0.2 m³/s 基流
3. **高基流来源 = IKW_IF 壤中流**：`libIKW_IF` 耗时 203s（全模型最慢模块），说明壤中流计算量巨大
4. **峰值提前 38h**：汇流速度过快，与 MANNING=0.08 和陡坡（平均 22°）有关

### 物理分析
IKW_IF 壤中流公式：
```
layer_q = KI * rootDepth/1000 * s0 * k * CellWidth
```
其中 `k = Conductivity/1000/3600 * (moisture/porosity)^campbell_exponent`

- 旧 0_SLOPE 平均被截断为 0.01，新 0_SLOPE 平均 0.405 → **坡度效应增加 40 倍**
- MOIST_IN=0.85 → `k` 中 `(0.85)^7 ≈ 0.32`
- Conductivity=15 → `k` 基础值较高
- **KI=1.0（默认）没有抑制效应**

### 结论
必须大幅削减 IKW_IF 壤中流。最有效手段：
1. **降低 KI**（直接乘数，效果最显著）
2. **降低 MOIST_IN**（降低初始土壤水分，指数级影响 k）
3. **降低 Conductivity**（降低 k 基础值）
4. **提高 MANNING**（减缓汇流，修正峰值提前）

---

