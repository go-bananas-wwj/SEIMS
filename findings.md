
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

## 2026-04-30~05-01: 14轮并行参数扫描系统优化

### 扫描基础设施
创建了 `scripts/parallel_param_scan_v2.py`，利用 16 核并行运行 SEIMS 模型：
- 每个模型 `-thread 1`（避免内部 OpenMP 竞争）
- 每个模型独立 `-task <name>`，输出到独立目录
- MongoDB `PARAMETERS_SPEC` 预先插入完整参数记录
- 使用 `multiprocessing.Pool` 并行启动，16 组约 5 分钟完成

### 14轮扫描结果汇总

| 轮次 | 扫描参数 | 最佳 NSE | 关键发现 |
|------|----------|----------|----------|
| 1 | MANNING × CH_N | 0.4185 | 影响极小，MANNING=0.03 略好 |
| 2 | FAST_RATIO × KI | 0.4253 | FR=0.9 + KI=0.005 最佳 |
| 3 | FAST_RATIO × KI 细化 | 0.4256 | FR=0.88, KI=0.007 更优 |
| 4 | GW0 × KG | 0.4256 | KG=0.1 必须保持，GW0 影响小 |
| 5 | MOIST_IN × CONDUCTIVITY | 0.4419 | C=30+M=0.6 NSE高但TTP=71h |
| 6 | C × M 细化 | 0.4312 | C=80+M=0.65 平衡(NSE=0.43,TTP=7h) |
| 7 | MACROPORE × FC_ADJUST | 0.4463 | MF=18 最佳，FC_ADJUST=1.0 必须 |
| 8 | ANISOTROPY × OL_SPEED | 0.4474 | OL_SPEED=0.5 略好，ANISOTROPY=15 最佳 |
| 9 | FAST_RATIO × KI 超细化 | 0.4479 | FR=0.89 略好，提升进入平台期 |
| 10 | C × M 更低区域 | 0.4521 | C=70+M=0.62 突破 |
| 11 | C × M 超细化 | 0.4625 | C=72+M=0.61 再次突破 |
| 12 | MACROPORE × C | 0.4662 | MF=20 NSE最高但TTP=72h |
| 13 | MF 扩展 × C | 0.4654 | MF=22, C=68, NSE最高且TTP=8.6h |
| 14 | C × MF 超细化 | 0.4626 | C=66, MF=21, 综合评分最佳 |

**总计：224 组参数组合，NSE 从 ~0.366 提升到 0.4654**

### 关键参数敏感性排序（从高到低）

| 排名 | 参数 | 最优值 | 说明 |
|------|------|--------|------|
| 1 | **MOIST_IN** | 0.61 | 临界参数，±0.01 导致 TTP 从 7h 跳到 72h |
| 2 | **CONDUCTIVITY** | 66~72 | 与 MOIST_IN 强交互 |
| 3 | **MACROPORE_FACTOR** | 21~22 | NSE 随 MF 增加而提升，但 TTP 也增加 |
| 4 | **FAST_RATIO** | 0.89 | 0.88~0.90 是 sweet spot |
| 5 | **KI** | 0.007 | 0.005~0.008 范围 |
| 6 | **KG** | 0.1 | 必须保持，过小导致严重滞后 |
| 7 | **MANNING** | 0.03 | 影响很小 |
| 8 | **CH_N** | 0.18 | 影响很小 |
| 9 | **OL_SPEED_FACTOR** | 0.5 | 影响很小 |
| 10 | **ANISOTROPY** | 15 | 影响很小 |
| - | FC_ADJUST | 1.0 | **绝对不能动** |
| - | GW0 | 0.5 | 影响很小 |

### 双稳态现象确认
MOIST_IN 和 CONDUCTIVITY 的组合存在**双稳态**：
- **低 MOIST_IN（<0.58）+ 低 CONDUCTIVITY**：TTP ≈ 72h，NSE 0.40~0.46
- **高 MOIST_IN（>0.65）+ 任何 CONDUCTIVITY**：TTP ≈ 7h，NSE 0.33~0.37
- **中间带（MOIST_IN=0.60~0.63）**：TTP 7~9h，NSE 0.43~0.46（最佳区域）

### 当前最佳参数（2个方案）

**方案 A：综合评分最佳（已保存到 SingleRun）**
```
ANISOTROPY=15, CH_N=0.18, CONDUCTIVITY=66, FAST_RATIO=0.89
FC_ADJUST=1.0, GW0=0.5, KG=0.1, KI=0.007, K_BLOW=1
LAG_SNOW=0.3, MACROPORE_FACTOR=21, MANNING=0.03
MOIST_IN=0.61, OL_SPEED_FACTOR=0.5
```
- NSE = 0.4626
- PBIAS = 0.56%
- PeakError = -14.20%
- TimeToPeakError = 7.83h

**方案 B：NSE 最高**
```
CONDUCTIVITY=68, MACROPORE_FACTOR=22
```
- NSE = 0.4654
- TTP = 8.58h
- PeakError = -17.15%

### 参数扫描极限
经过 224 组参数组合的系统性扫描，NSE 停滞在 ~0.465，距离 0.5 还有 0.035 的差距。
**仅凭参数调整难以突破 0.5**，需要其他手段：
1. **模块结构调整**（如启用/禁用 SNO_SP 融雪模块）
2. **数据质量检查**（SOILCODE=0 单元占比 61.7%）
3. **代码层面修改**（如 IKW_IF 产流机制、PERCO_DARCY 渗漏逻辑）

### 脚本改进
- `parallel_param_scan_v2.py` 增加了综合评分机制：
  `SCORE = NSE - 0.008*|TTP| - 0.002*|PeakError| - extra_penalty(TTP>12 or PeakError>25)`
  避免选择 TTP 极差（72h）的高 NSE 组合。

### 文件保存
- 最佳结果保存到：`challenges/BEST_FINAL_NSE0463/`
- 包含：Q.txt, param.cali, evaluation_report.md, hydrograph_comparison.png

---

## 2026-05-01 MongoDB 重建与 FILE_OUT_SPEC segfault 修复

### 灾难经过
1. MongoDB WiredTiger 损坏（checksum mismatch, WT_PANIC, salvage failed）
2. 数据目录备份到 `mongo_data_broken_20260501_081031`
3. 重新启动 mongod 失败，需删除 `WiredTiger.lock`

### 重建流程
```bash
# 1. 启动 MongoDB
mongod --dbpath /workspace/seims-dev/mongo_data --fork --logpath /var/log/mongod.log --bind_ip 127.0.0.1

# 2. 运行完整预处理（从源数据重建）
PYTHONPATH=seims python3 -c "from preprocess.main import workflow; workflow()" \
  -ini /workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/preprocess_linux.ini

# 3. 关键：必须同时运行以下三个导入步骤
python3 seims/preprocess/db_import_model_parameters.py   # PARAMETERS 表（427条）
python3 seims/preprocess/spatial_raster_to_mongodb.py      # SPATIAL GridFS
python3 seims/preprocess/model_initial_outputs.py          # FILE_OUT, FILE_IN
```

### 重建陷阱
- **陷阱 1**：仅运行 `initial_params_from_txt` 只有 200+ 参数，缺失 terrain/soil 参数
- **陷阱 2**：GridFS 文件必须含 `metadata.INCLUDE_NODATA: "FALSE"`，否则 `Load XXXXX failed!`
- **陷阱 3**：`CELLSNUM` 必须等于有效单元数（68406），不能填全图尺寸（122767）
- **陷阱 4**：SOILLOOKUP 集合必须是 SSURGO MUKEYs，非 youwuzhen 的 231xxxxx

### FILE_OUT_SPEC segfault（C++ bug）
**根因**：`DataCenterMongoDB::GetSelectedFileOutVector()` 第 340 行在 `else` 分支前调用 `bson_destroy(b)`，导致 else 分支使用已释放 bson → segfault。

**触发条件**：MongoDB 中存在 `FILE_OUT_SPEC` 集合且有匹配当前 task 的文档。

**修复**（`seims/src/seims_main/base/data/DataCenterMongoDB.cpp`）：
- 将 `bson_destroy(b)` 从 peek 之后移到 if-else 分支内部和函数末尾
- 在函数返回前统一销毁 `b` 和 `cursor`

**Workaround（紧急恢复）**：
```python
# 删除 FILE_OUT_SPEC，回退到 file.out
db.drop_collection('FILE_OUT_SPEC')
```

### 验证结果
- 重建后首次运行：NSE = 0.4631（与损坏前 0.4626 一致）
- PBIAS = 0.24%
- TimeToPeakError = 7.92 h
- 所有 18 个 VC 参数正确加载
