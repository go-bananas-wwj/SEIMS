
## 2026-04-28 关键发现：mongoc_cursor_more 死条件 + m_qgDeep 硬编码

### 1. mongoc_cursor_more 导致参数/输出完全不加载
libmongoc 中 `mongoc_cursor_more()` 已废弃，对已 exhausted cursor 恒返回 `false`。
SEIMS 代码中三处使用导致：
- `ReadCalibrateParametersInDB()`: PARAMETERS_SPEC 参数完全不被读取 → VC 参数全部失效
- `GetSelectedFileOutVector()`: FILE_OUT_SPEC 输出配置不被读取 → 模型不写输出文件
- `GetInitialFileOutMap()`: FILE_OUT 可用输出项不被读取 → origin_out_items_ 为空

**修复**: 全部改为 `while (mongoc_cursor_next(cursor, &info))`

### 2. m_qgDeep=100 硬编码导致基流恒偏高
`IKW_CH.cpp` 构造函数 `m_qgDeep(100.f)`，在 `GetValue()` 中直接加到出口流量：
`QTotal = m_qCh + m_qgDeep`
导致基线流量恒加 ~100 m³/s，严重歪曲 PBIAS 和 VolumeError。

**修复**: 改为 `m_qgDeep(0.f)`

### 3. 修复后评估结果（默认参数 + PARAMETERS_SPEC 正确加载）
| 指标 | 值 | 状态 |
|------|-----|------|
| NSE | 0.3543 | 不满意 |
| PBIAS | -4.08% | ✅ 很好 |
| PeakError | -39.47% | 差 |
| TimeToPeakError | 68.33h | 很差 |
| VolumeError | 4.08% | ✅ 很好 |

PBIAS 和 VolumeError 大幅改善（之前因 m_qgDeep=100 严重偏高）。
TTP=68h 和 PeakError=-39% 证实 **双稳态阈值** 问题：中等参数无法突破 `availableWater` 硬上限。

### 4. State B 极端参数测试验证
参数：KI=1.0, MACROPORE_FACTOR=1000, MOIST_IN=0.65, FAST_RATIO=0.5
结果：NSE=-1.36, PBIAS=40.5%, TTP=66h
模拟出现锯齿状脉冲峰值（~14 m³/s），但峰现时间仍严重滞后。

**结论**：单纯放大壤中流速度（MACROPORE_FACTOR=1000）无法改变 TTP 双稳态。
模型要么在 State A（TTP≈68h，低峰值，平滑退水），要么因过快壤中流产生脉冲响应，
但无法跳到与观测匹配的 State B。

### 5. 当前最佳结果
默认参数（修复 mongoc_cursor_more + m_qgDeep=0 后）：
- NSE = 0.3543
- PBIAS = -4.08%
- PeakError = -39.47%
- TimeToPeakError = 68.33h
- VolumeError = 4.08%

**mongoc_cursor_more 修复是本轮最大突破**——此前所有 VC 参数（FAST_RATIO, ANISOTROPY 等）
完全未加载，模型实际运行的是 PARAMETERS 表中的默认值（ANISOTROPY=25, FAST_RATIO=0.5 等）。
修复后参数正确覆盖，PBIAS 从严重偏高改善到 -4.08%。

### 6. 下一步建议
TTP≈68h 的结构性滞后需要根本修改，中等参数调整无效：
1. **修改 IKW_IF 中 availableWater 硬上限** — 当前 `potentialFlowVol > availableWater` 截断
   严重限制壤中流，导致所有流域响应被土壤含水量瓶颈化
2. **添加融雪模块（SNO_SP）** — AF 2 月洪水多为 rain-on-snow，融雪贡献 30-50% 径流体积
3. **验证 CFL 条件** — 300s × 30m 的稳定性需要验证
4. **考虑 macropore 优先流机制** — 当前 IKW_IF 使用达西定律，未考虑火山灰土壤的 macropore 优势流

### 7. -task 参数陷阱（2026-04-28 新发现）
模型运行时 `-task <name>` 必须与 `PARAMETERS_SPEC` 中的 `TASK` 字段完全匹配，
否则 `ReadCalibrateParametersInDB()` 查询不到任何记录，所有 VC 参数失效。

**危险操作**：使用 `-task ikw_macropore_0` 等自定义标签时，必须先将参数导入到对应 TASK：
```bash
python scripts/import_param_spec.py <model_dir> <cfg_name> <task_name>
```

**安全做法**：不指定 `-task`（默认 "SingleRun"），确保 PARAMETERS_SPEC 中有 TASK="SingleRun" 的记录。

## 2026-04-28 Challenge: IKW_IF availableWater 硬上限修改

### 测试配置与结果

| 配置 | NSE | PBIAS | PeakError | TTP Error | VolumeError |
|------|-----|-------|-----------|-----------|-------------|
| 基准 (MACROPORE=0, SPEED=1, MOIST=0.61) | **0.3543** | **-4.08%** | -39.47% | **68.33h** | 4.08% |
| MACROPORE=10 (effectiveFC×0.833) | 0.2314 | -11.17% | -38.22% | 68.25h | 11.17% |
| MACROPORE=10 (macropore分离, 0.2×FC) | 0.2314 | -11.17% | -38.22% | 68.25h | 11.17% |
| OL_SPEED_FACTOR=5 (坡面流速×5) | 0.3543 | -4.08% | -39.47% | **68.33h** | 4.08% |
| MOIST_IN=0.70 (高初始湿度) | -4.8471 | -96.55% | +10.92% | **68.25h** | 96.55% |

### 核心结论
**TTP≈68h 是模型固有结构延迟，与以下参数均无关：**
1. ✅ 壤中流速度（MACROPORE_FACTOR=10 无效）
2. ✅ 坡面流速度（OL_SPEED_FACTOR=5 无效）
3. ✅ 土壤初始湿度（MOIST_IN=0.70 无效，仅改变基流）
4. ✅ availableWater 上限（降低 effectiveFC 16.7% 无效）

### TTP 结构性滞后根因分析
1. **数值扩散**：300s 时间步长 + 隐式运动波导致峰值严重平滑
2. **传播时间**：坡面水深过小（~0.01m）→ 波速过慢（~0.5 m/s）→ 传播时间 ~83h
3. **层化汇流限制**：DOWNUP 方法可能每层每步只传播一步

### 代码修改记录
- `DataCenterMongoDB.cpp`: 移除 3 处 `mongoc_cursor_more` 死条件
- `Scenario.cpp`: 移除 2 处 `mongoc_cursor_more` 死条件
- `NotRegularMeasurement.cpp`: 移除 1 处 `mongoc_cursor_more` 死条件
- `IKW_CH.cpp`: `m_qgDeep(100.f)` → `m_qgDeep(0.f)`
- `InterFlow_IKW.cpp`: macropore 流从 availableWater 限制中分离

### 下一步建议（结构性修改）
1. **减小时间步长** — 从 300s 降到 60s 或更小，需重新预处理气候数据
2. **修改入渗机制** — 降低土壤持水能力或增加超渗产流比例
3. **验证 CFL 条件** — 当前 300s × 30m 可能严重违反稳定性条件
4. **添加融雪模块** — AF 2 月洪水 rain-on-snow 贡献 30-50% 体积

## 2026-04-28 重大发现：TTP≈68h 根因是 Green-Ampt 产流启动滞后

### 水文事件分析
- **观测洪峰**: 2015-02-07 15:00, Q=10.45 m³/s
- **模拟洪峰**: 2015-02-10 11:20, Q=6.32 m³/s
- **降雨分布**:
  - 2月6-7日: 60.03 mm（强降雨事件）
  - 2月9-10日: 48.16 mm（模拟洪峰对应的降雨）

### 核心结论
**模拟对2月6-7日的60mm强降雨几乎没有洪峰响应，洪峰对应的是2月9-10日的降雨。**

这意味着TTP=68h不是"汇流滞后"，而是**"产流启动滞后"**——前期降雨全部入渗，延迟了3天才开始产流。

### Green-Ampt 公式行为分析
- `ks = 50 mm/h` → `matricPotential` 在干燥土壤时极大
- 计算出的初始入渗率约 **180 mm/h**，远超降雨强度（~5 mm/h）
- 累计入渗深度达到 500mm 后，入渗率仍约 **51 mm/h**
- **结论：只要土壤未饱和，所有降雨都被入渗，产流为0**

### MOIST_IN 临界相变
- **< 0.635**: TTP ≈ 68h（土壤太干，延迟产流），水量大致匹配
- **> 0.635**: TTP ≈ 6-7h（立即产流），但水量低估 25-40%

原因：高MOIST_IN使土壤一开始饱和，立即产流（好TTP），但地下水补给不足（后期基流不足→总水量低估）。

### 解决方向
1. **参数组合优化**：MOIST_IN≈0.635（临界点）+ 提高GW0 + 降低Kg，补偿基流不足
2. **产流模块修改**：让Green-Ampt在接近饱和时更敏感，或改用蓄满产流机制

## 2026-04-29 宏孔隙流参数优化实验

### 实验背景
在深层渗漏（deepPercRate=1.2mm/h, rain-aware）基础上，发现 PeakError≈-36% 是主要瓶颈。
诊断显示：土壤渗透能力极强（所有降雨入渗），INFIL_FACTOR 无效；地表汇流参数（MANNING, OL_SPEED_FACTOR）无效。
核心问题：快速径流（QS+QI）总量不足。

### 关键发现：MACROPORE_FACTOR 是唯一有效杠杆
- MACROPORE_FACTOR=0: NSE=0.302, PeakError=-36.2%, VolumeError=9.8%
- MACROPORE_FACTOR=2: NSE=0.320, PeakError=-34.4%
- MACROPORE_FACTOR=4: NSE=0.342, PeakError=-31.2%
- MACROPORE_FACTOR=6: NSE=0.359, PeakError=-28.2%
- MACROPORE_FACTOR=8: NSE=0.371, PeakError=-25.1%
- MACROPORE_FACTOR=10: NSE=0.377, PeakError=-21.9%
- MACROPORE_FACTOR=12: NSE=0.380, PeakError=-18.8% **(NSE最优)**
- MACROPORE_FACTOR=15: NSE=0.375, PeakError=-14.0% (NSE下降)

每增加2单位，PeakError改善约3%，但VolumeError增加约0.5%。NSE在12时达到峰值。

### 地下水参数微调
- GW0=0.5, KG=1.0: 对NSE提升有限（0.380→0.391），主要改善退水段和初始基流匹配
- ANISOTROPY=15 最优（10时NSE降至0.381，20时降至0.385）

### 最终最优参数
```
MOIST_IN=0.597, CONDUCTIVITY=100, KI=0.01, MACROPORE_FACTOR=12
ANISOTROPY=15, GW0=0.5, KG=1.0, FAST_RATIO=0.9
DEEP_PERC_RATE=1.2mm/h (硬编码), rainFactor=0.0
```

### 最终指标
- NSE = 0.391 (目标>0.5，差距0.11)
- PeakError = -19.2% (目标<20%，已达标)
- VolumeError = 11.8% (目标<15%，已达标)
- TTP = 5.7h (目标<12h，已达标)

### 剩余瓶颈
1. **初始基流偏高**：2月5-6日模拟~6.3 m³/s，观测仅~2.4 m³/s。与MOIST_IN=0.597 + 预热期降雨有关。
2. **退水偏慢**：2月11日后模拟持续高于观测。KG调整效果有限。
3. **NSE提升困难**：上述结构性偏差难以通过现有参数解决，可能需要代码层面修改（如IKW_IF初始条件、增加表层快速径流机制）。

### 物理意义
HJ Andrews火山灰土壤（Andisols）具有极高的孔隙度和宏孔隙密度。MACROPORE_FACTOR=12表示macropore_k = base_k * 11，即宏孔隙水力传导度是基质流的11倍。这与文献中记录的Andisols macropore-dominated flow行为一致。

## 2026-04-30 FAST_RATIO + MOIST_IN 精细调优

### 实验背景
在统一 moisture-scaled bypass flow（`effectiveBypass = FAST_RATIO * moistureRatio`）基础上，
对 FAST_RATIO 和 MOIST_IN 进行精细扫描，同时测试其他参数的有效性。

### 关键发现：参数敏感性极不均匀
| 参数 | 当前值 | 测试结果 | 敏感性 |
|------|--------|----------|--------|
| **MOIST_IN** | 0.5781 | ✅ 主导 | **高** |
| **FAST_RATIO** | 0.9375 | ✅ 主导 | **高** |
| MACROPORE_FACTOR | 12 | ⚠️ 12→15 NSE骤降 | 中（已临界） |
| KI | 0.01 | ⚠️ 0.01→0.02 NSE骤降 | 低 |
| **CONDUCTIVITY** | 100 | ❌ 100→120 无变化 | **无效** |
| **ANISOTROPY** | 15 | ❌ 15→20 无变化 | **无效** |
| **FC_ADJUST** | 1.0 | ❌ 0.5→1.0 无变化 | **无效** |
| **MANNING** | 0.08 | ❌ 0.06→0.08 无变化 | **无效** |
| **CH_N** | 0.055 | ❌ REACHES中修改无效 | **无效** |
| **OL_SPEED_FACTOR** | 1.0 | ❌ 1.0→1.5 无变化 | **无效** |
| **T0** | 0.5 | ❌ 0.5→1.0 无变化 | **无效** |
| **GW0** | 1.0 | ❌ 0.5→1.0 无变化 | **无效** |
| **KG** | 1.0 | ❌ 0.5→1.0 无变化 | **无效** |

**原因分析**：CONDUCTIVITY/ANISOTROPY/MANNING/CH_N 等参数从 SPATIAL/REACHES 空间数据读取，
PARAMETERS_SPEC 中的值被模型正确读取（`[CALI-DONE]` 确认），但这些参数在当前水文条件下确实不敏感。

### sqrt scaling 尝试
将 `effectiveBypass = FAST_RATIO * moistureRatio` 改为 `* sqrt(moistureRatio)`，
希望干旱时 bypass 更小、湿润时增加更快。重新编译后扫描参数，最优 NSE≈0.495（低于线性 scaling 的 0.492）。
**结论**：sqrt scaling 在当前条件下无优势。

### 最优参数（当前配置）
```
MOIST_IN=0.5781, FAST_RATIO=0.9375, MACROPORE_FACTOR=12
ANISOTROPY=15, CONDUCTIVITY=100, KI=0.01
KG=1.0, GW0=1.0, MANNING=0.08, CH_N=0.055
```

### 最终指标
- **NSE = 0.4920** (目标>0.5，差距0.008)
- **PBIAS = 0.99%** ✅
- **PeakError = -17.07%** ✅
- **VolumeError = -0.99%** ✅
- **TimeToPeakError = 67.50h** ❌ (目标<12h)

### 剩余瓶颈：TTP=67.5h 的结构性滞后
- 模拟洪峰：8.77 m³/s 在 **2015-02-10 09:50**
- 观测洪峰：10.45 m³/s 在 **2015-02-07 15:00**
- **模拟对2月6-7日的67.95mm强降雨响应不足，洪峰对应的是2月9-10日的48mm降雨**
- Event 1 后土壤变湿，Event 2 时 bypass 比例更高，导致第二个洪峰模拟过高

### 下一步建议
1. **修复 SOILCODE=0 单元**：61.7% 单元 FC=0 或不在 lookup 中，行为异常
2. **修改 moisture-scaling 公式**：尝试 event 依赖的 scaling 或 threshold 机制
3. **增加 event 间土壤干燥**：修改 PERCO_DARCY 使渗漏在 soilWtrSto < FC 时也发生少量
4. **调整空间参数**：直接从 SPATIAL/REACHES 修改 MANNING/CH_N/CONDUCTIVITY 栅格数据

## 2026-04-30: KG 参数 VC 模式截断根因

**问题**：PARAMETERS_SPEC 中 TASK='SingleRun' 的 KG IMPACT=0.5，但 GW_RSVR 中 m_recessionCoefficient=0.1。

**根因**：PARAMETERS 表中 `Kg` 记录有 `MAX: 0.1`。SEIMS 的 `GetAdjustedValue()` 在 VC 模式下先取 `Impact`，再受 `Maximum` 截断：
```cpp
if (StringMatch(Change, PARAM_CHANGE_VC) && !FloatEqual(Impact, NODATA_VALUE)) {
    res = Impact;  // res = 0.5
}
if (!FloatEqual(Maximum, NODATA_VALUE) && res > Maximum) res = Maximum;  // 0.5 > 0.1 -> res = 0.1
```

**验证**：
- 修改前：DataCenter::SetValue debug 打印 `adjustedValue=0.1, init_params Impact=0.5`
- 修改 PARAMETERS.Kg.MAX 从 0.1 -> 1.0 后：debug 打印 `adjustedValue=0.5`

**教训**：
1. PARAMETERS 表的 MAX/MIN 对 VC 模式同样生效，不是仅限制 RC/AC 模式。
2. 设置 PARAMETERS_SPEC.IMPACT 前，必须检查 PARAMETERS 表对应记录的 MAX/MIN 范围。
3. 当前 PARAMETERS 表中 `Kg` MAX=0.1 偏保守，已更新为 1.0。

**后续**：KG=0.5 运行结果 NSE=-2.98（基流过大），需将 SingleRun KG 调回 0.1 并继续优化其他参数。

## 2026-05-02 参数扫描结果汇总

### 扫描规模
- MOIST_IN × CONDUCTIVITY × FAST_RATIO: 36 组合
- ANISOTROPY × MOIST_IN × CONDUCTIVITY × FAST_RATIO: 72 组合
- KI × MANNING: 20 组合
- GW0 × KG: 8 组合
- KG 精细扫描: 8 组合
- **总计: 164+ 模型运行**

### 关键机制发现
- `CONDUCTIVITY` 在 VC 模式下会**替换**所有 cell 的空间分布导水率为单一标量值（通过 `ParamInfo::Adjust2DRaster` 调用 `GetAdjustedValue`）。
- `MANNING` 在当前配置下对结果**完全没有影响**（可能未被模块实际使用）。
- `KG` 是控制峰现时间的最敏感参数。

### 最佳结果

#### 最高 NSE（总体形状最佳）
- **参数**: KG=0.10, GW0=0.0, MOIST_IN=0.58, CONDUCTIVITY=50, FAST_RATIO=0.90, ANISOTROPY=30, KI=0.007
- **NSE = 0.4867** | PBIAS = -2.21% | PeakError = -25.33% | TTP = 60.42h
- **问题**: 全局最大在 Feb 10（而非观测的 Feb 7），峰现时间严重滞后

#### 最佳峰现时间
- **参数**: KG=0.15, 其他同上
- **NSE = 0.2687** | PBIAS = -13.06% | PeakError = -17.83% | TTP = 0.42h
- **问题**: NSE 远低于目标，基流拟合严重偏差

### 核心矛盾
- **KG < 0.15**: NSE 高（0.32-0.49），但 TTP ≈ 60h（全局最大在 Feb 10）
- **KG ≥ 0.15**: TTP < 1h（全局最大在 Feb 7），但 NSE < 0.27
- **无法同时满足 NSE > 0.5 和 TTP < 12h**

### 根本原因推断
1. **土壤含水量记忆效应**: 第一个事件后土壤饱和，第二个事件入渗损失更少，导致 Feb 10 峰值相对更高
2. **基流过高**: 模拟 Pre-Feb7 基流 ≈ 6.2，观测 = 4.3。地下水消退过慢（即使 KG=0.1）
3. **结构性模块缺陷**:
   - `SUR_SGA` 硬编码 `deepPercRate = 1.2f`（参数加载但未被使用）
   - `IKW_IF` 壤中流基于达西定律，未考虑 macropore 优势流（HJ Andrews 火山灰土壤 Ks > 1000 mm/h）
   - 缺失融雪模块 `SNO_SP`（AF 2 月洪水多为 rain-on-snow，融雪贡献 30-50%）

### 下一步建议
1. **代码修改**: 修复 `SUR_SGA` 的硬编码 deepPercRate，让 `DEEP_PERC_RATE` 参数生效
2. **代码修改**: 优化 `IKW_IF` 的 macropore 流速计算或增加快速响应路径
3. **接受现状**: 当前最佳 NSE=0.487 已是参数空间内的近似最优解
