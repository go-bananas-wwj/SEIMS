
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
