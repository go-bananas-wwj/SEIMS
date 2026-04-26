# SEIMS Storm Model 调整记录

> 项目：demo_youwuzhen30m_model（storm 模式）  
> 时间：2026-04-22 ~ 2026-04-23  
> 分支：revise-fxy

---

## 1. LANDUSE GridFS 数据损坏修复

### 问题描述
`0_LANDUSE` GridFS 数据损坏，所有 5976 个单元格的值均为 6，而原始 TIFF 应包含 `[4, 6, 8, 18, 32, 104, 106]` 多种土地利用类型。

### 影响
- 流域内所有单元格被识别为同一种土地利用（ID=6）
-  canopy interception、地表径流等参数完全失真

### 修复措施
从原始 TIFF 文件重新写入 `0_LANDUSE` 及其子集到 MongoDB GridFS。

### 验证
- 修复后 GridFS 中 `0_LANDUSE` 值分布与原始 TIFF 一致

---

## 2. MOIST_IN 初始化逻辑修正

### 问题描述
`StormGreenAmpt::InitialOutputs()` 中使用 `m_soilFC[i][j]`（田间持水量，约 0.19）初始化土壤水分存储：
```cpp
m_soilWtrSto[i][j] = m_initSoilWtrStoRatio[i] * m_soilFC[i][j];
```
导致即使 `MOIST_IN=1.0`，土壤实际储水量仅为孔隙度的约 50%，存在大量入渗空间。

### 影响
- 79 mm 降雨几乎全部被 Green-Ampt 入渗吸收
- 无地表径流产生，模拟峰值流量仅 ~0.05 m³/s（观测 2.65 m³/s）

### 修复措施
修改为使用孔隙度（Porosity）初始化：
```cpp
m_soilWtrSto[i][j] = m_initSoilWtrStoRatio[i] * m_soilPor[i][j];
```

### 验证
- 修复后土壤初始储水接近饱和，入渗能力显著下降
- 地表径流开始出现

---

## 3. 降雨数据单位转换修复

### 问题描述
**核心单位不匹配**：
- 5 分钟降水 CSV 文件（`2015_PCP_UTCTIME_5.csv`）中的值为 **mm/5min**（每个时间步长的累积降水量）
- 预处理脚本 `db_import_precipitation.py::regular_data_from_txt()` 将这些值**原样存入** MongoDB `DATA_VALUES`
- 但模型 `PI_MCS` 的 STORM 模式 slope correction 代码明确假设输入单位为 **mm/h**：
  ```cpp
  m_pcp[i] = m_pcp[i] * m_hilldt * 0.0002777777777777778 * cos(atan(m_slope[i]));
  // 即：m_pcp * dt / 3600
  ```
- 后果：实际有效降雨仅为应有值的 **1/12**（300/3600），导致降雨严重不足

### 影响
- 模型使用的总有效降雨约 4 mm（应为 48.5 mm）
- 峰值流量几乎为零

### 修复措施
#### 3.1 临时修复（已验证）
手动将 MongoDB 中所有 `TIMESTEP=300` 的 P 记录乘以 12：
```python
# 5min -> mm/h: multiply by 12
for doc in db.data_values.find({'TIMESTEP': 300, 'TYPE': 'P'}):
    db.data_values.update_one({'_id': doc['_id']}, {'$set': {'VALUE': doc['VALUE'] * 12}})
```

#### 3.2 永久修复（代码修改）
修改 `db_import_precipitation.py::regular_data_from_txt()`，在导入时自动转换：
```python
p_value = float(clim_data_v)
# For sub-hourly precipitation data (e.g., storm mode with timestep < 3600s),
# the model's PI_MCS module assumes mm/h input and converts using dt/3600.
# Thus, we must convert mm/timestep -> mm/h here.
if timestep < 3600:
    p_value = p_value * 3600.0 / timestep
precipitation.append(p_value)
```

同时清理了 `storm_data_from_txt` 的重复定义和废弃代码。

### 验证
| 指标 | 修复前 | 修复后 | 观测值 |
|------|--------|--------|--------|
| Q 峰值 | ~0.05 m³/s | **2.82 m³/s** | **2.65 m³/s** |
| QS 峰值 | 极小 | 2.72 m³/s | — |
| QI 峰值 | 极小 | 0.12 m³/s | — |

- 峰值时间和幅度均与观测高度吻合
- 地表径流（QS）成为主导，符合暴雨事件的物理预期

#### 端到端预处理脚本验证（2026-04-23）
1. 将 MongoDB 中 5-min P 数据恢复为原始值（除以 12）
2. 运行修复后的 `db_import_precipitation.py` 重新导入
3. 确认数据库中 5-min 数据自动转换为 mm/h（总和 582 = 48.5 × 12）
4. 运行模型，Q 峰值仍为 **2.822 m³/s**，与手动修复结果完全一致
5. 日尺度降水数据（timestep=86400）未受影响

---

## 4. 调试代码清理

### 清理内容
- `StormGreenAmpt.cpp`：移除大量 `TRACE_CSV` 和初始化调试输出，仅保留 `#ifdef _DEBUG` 下的精简调试
- `Interception_MCS.cpp`：移除 `TRACE_CSV` 调试输出
- `db_import_precipitation.py`：删除重复的 `storm_data_from_txt` 和 `split_value_ranges` 定义，移除废弃的 pandas 依赖代码

### 验证
- 重新编译通过（`PI_MCS`、`SUR_SGA` 均成功链接）
- 运行结果与清理前完全一致（Q 峰值 2.822 m³/s）

---

## 5. 关键文件变更摘要

| 文件 | 变更类型 | 说明 |
|------|----------|------|
| `seims/src/seims_main/modules/hydrology/SUR_SGA/StormGreenAmpt.cpp` | 修改 | MOIST_IN 初始化改用 Porosity；清理调试输出 |
| `seims/src/seims_main/modules/hydrology/PI_MCS/Interception_MCS.cpp` | 修改 | 清理 TRACE_CSV 调试输出 |
| `seims/preprocess/db_import_precipitation.py` | 修改 | 自动单位转换（mm/timestep → mm/h）；删除重复代码 |

---

## 6. Andrews Forest 新流域接入记录（Phase 0）

### 6.1 数据整理
- 解压 `Andrews_Forest_model.zip` 和 `data_prepare.zip` 到 `/workspace/SEIMS/data/Andrews_Forest/`
- 重命名模型目录为 `demo_AndrewsForest30m_model`（C++ 模型从目录名推断数据库名）
- 修正所有 `.ini` 文件中的 Windows 路径为 Linux 路径

### 6.2 关键发现

#### 降雨数据单位不同
- **youwuzhen**: `pcp_5min.csv` 值为 **mm/5min**（累积量）→ 需要 ×12 转换为 mm/h
- **Andrews Forest**: `pcp_Intensity_5min.csv` 值为 **mm/h**（强度）→ **不能** ×12
- **修复**: 在 `db_import_precipitation.py` 中加入文件名启发式：`若文件名含 'intensity'，跳过单位转换`

#### MongoDB 导入后缺失关键集合
- `ImportMongodbClass.workflow()` 未创建 `FILE_OUT_SPEC` 和 `FILE_IN` 集合
- **修复**: 从 youwuzhen 数据库复制集合并更新时间范围

#### param.cali 中 MANNING=0 导致数值灾难
- Manning=0 → 零摩擦 → 无限流速 → 模型死循环
- **修复**: 改为 MANNING=0.05（森林河道典型值）

#### 模型运行卡死（待解决）
- `seims_omp` 启动后 CPU 7000%+，无任何 stdout/stderr，无输出文件
- 可能原因：D8 流向方法与现有空间栅格数据不匹配、模块初始化死锁、或长事件数据导致的内存问题
- **状态**: 待进一步 C++ 级调试

### 6.3 区域配置文件
已创建 `seims/agent/knowledge/regions/Andrews_Forest_profile.yaml`，记录流域特征、已知问题和修复历史。

---

## 7. 后续建议

1. **解决 Andrews Forest 模型卡死问题**：对比 youwuzhen 和 AF 的数据库差异，或使用 gdb 调试 C++ 启动流程
2. **参数校准**：当前 `param.cali` 设置了 `Conductivity=0.1` 和 `sw_cap=0.5`，但大部分改善来自降雨和 MOIST_IN 修复。可尝试移除这些校准参数，检验默认参数的表现。
3. **水体验证**：对比模拟总径流量与观测总量，计算 NSE、PBIAS 等指标。
4. **多事件验证**：用其他暴雨事件数据验证模型鲁棒性。

---

## 8. Andrews Forest NaN 输出调试记录（2026-04-24）

### 8.1 问题现象
模拟成功完成（~5:46），但所有输出文件（Q.txt、QI.txt、QS.txt、SBQG.txt、SBGS.txt）**全部为 `-nan`**。

### 8.2 排查过程
1. **排除 TRACE_CSV I/O 阻塞**：移除各模块的 `TRACE_CSV` debug 输出后，运行时间从 7+ 小时降至 ~5:46，但 NaN 依旧。
2. **排除多线程竞争**：单线程运行（`-thread 1`）仍产生 NaN。
3. **检查 GridFS 参数数据**：发现以下参数存在大量 `-9999` 或异常 `0.0`：
   - `0_CLAY`：126,100 个 `-9999`
   - `0_SAND`：126,100 个 `-9999`
   - `0_SOILDEPTH`：126,100 个 `-9999`
   - `0_POROSITY`：126,100 个 `0.0`（来自 NODATA fix 将 `-9999` → `0.0`）

### 8.3 根因分析
#### 根因 A：`0_POROSITY` 中的 `0.0`
`PERCO_DARCY` 模块计算：
```cpp
float rechargeCap = m_Conductivity[i][j] / 3600.f * m_timestep 
                    * CalPow(currentMoisture / m_Porosity[i][j], dcIndex);
```
当 `m_Porosity = 0.0` 且 `currentMoisture = m_initSoilWtrStoRatio * m_Porosity = 0.0` 时：
```
currentMoisture / m_Porosity = 0.0 / 0.0 = NaN
```
NaN 从 PERCO_DARCY → GW_RSVR → CH_DW，最终传播到整个输出。

#### 根因 B：`0_CLAY` / `0_SAND` 中的 `-9999`
`StormGreenAmpt::CalculateCapillarySuction()` 中：
```cpp
float cs = 10.0f * CalExp(6.5309f - 7.32561f * por + 0.001583f * CalPow(clay, 2) + ...);
```
当 `clay = -9999` 时，`CalPow(-9999, 2) = 9.998e7`，指数项溢出为 `inf`：
```
cs = 10 * exp(158268...) = inf
matricPotential = deficit * inf / 1000 = inf
p2 = ks * (infilDepth + inf) = inf
infilRate = (p1 + sqrt(p1^2 + 8*p2*dt)) / (2*dt) = NaN
```

### 8.4 修复措施
| 参数 | 修复前 | 修复后 | 说明 |
|------|--------|--------|------|
| `0_POROSITY` | `0.0` (126,100 个) | `0.001` | 避免 `0/0 = NaN` |
| `0_CLAY` | `-9999.0` (126,100 个) | `0.0` | 避免 `exp` 溢出 |
| `0_SAND` | `-9999.0` (126,100 个) | `0.0` | 避免 `exp` 溢出 |
| `0_SOILDEPTH` | `-9999.0` (126,100 个) | `0.0` | 避免负的 infilCap |

**修复脚本**（Python + PyMongo）：
```python
from pymongo import MongoClient
import struct

def fix_gridfs_nodata(filename, old_val, new_val):
    file_doc = db['SPATIAL.files'].find_one({'filename': filename})
    file_id = file_doc['_id']
    chunks = list(db['SPATIAL.chunks'].find({'files_id': file_id}).sort('n', 1))
    data = b''.join(chunk['data'] for chunk in chunks)
    # ... parse, replace, repack, reinsert chunks ...

fix_gridfs_nodata('0_POROSITY', 0.0, 0.001)
fix_gridfs_nodata('0_CLAY', -9999.0, 0.0)
fix_gridfs_nodata('0_SAND', -9999.0, 0.0)
fix_gridfs_nodata('0_SOILDEPTH', -9999.0, 0.0)
```

### 8.5 验证结果
- 重新运行后，Q.txt、QI.txt、QS.txt、SBQG.txt、SBGS.txt **全部恢复正常数值**
- Q.txt 峰值约 **1619 m³/s**（注意：此时 PI_MCS 代码已移除 `dt/3600` 转换因子，降水输入约为原始版本的 12 倍）

### 8.6 关键教训
1. **GridFS NODATA 替换需谨慎**：将 `-9999` 替换为 `0.0` 可能引入新的数学问题（除零）。对于分母参数（如 Porosity），应使用小的正数替代。
2. **预处理生成的参数需校验**：`0_CLAY`、`0_SAND`、`0_SOILDEPTH` 在 Apr 23 的预处理过程中被写入了大量 `-9999`，说明预处理脚本对缺失值的处理有缺陷。
3. **NaN 传播路径**：PERCO_DARCY → GW_RSVR → CH_DW 是地下水侧 NaN 的主要传播链；SUR_SGA → DEP_FS → IKW_OL 是地表侧传播链。

---

## 9. 后续建议

1. **修正预处理脚本**：确保 `0_CLAY`、`0_SAND`、`0_SOILDEPTH`、`0_POROSITY` 等土壤参数在缺失时使用合理的默认值（而非 `-9999` 或 `0`）。
2. **PI_MCS 降水单位确认**：当前 PI_MCS 的 STORM 模式 slope correction 代码移除了 `m_hilldt * 0.00027778`，需确认 Andrews Forest 的降水数据库单位是否为 mm/h（强度）还是 mm/timestep（累积量）。
3. **参数校准**：在消除 NaN 后，Q 峰值 1619 m³/s 远高于观测值 10.5 m³/s，需要校准 Manning、Conductivity、Depression 等参数。
4. **建立 GridFS 数据校验流程**：在每次预处理后自动检查关键参数的最小值、最大值、NODATA 比例。

---

# SEIMS Storm Model 调整记录 — Andrews Forest

> 项目：demo_AndrewsForest30m_model（storm 模式）
> 时间：2026-04-25
> 分支：revise-fxy

---

## AF-1. 0_SLOPE GridFS 数据严重损坏

### 问题描述
`0_SLOPE` GridFS 数据严重损坏：
- 平均坡度：0.0011 rad（~0.06°）
- 中位数：0
- 99.7% cell < 0.01
- 与实际平均 15°（~0.26 rad）严重不符

### 影响
- `IKW_IF` 壤中流流速极低（`s0 = Max(m_s0, 0.01)`，旧数据被截断为 0.01）
- 峰现时间严重滞后 220 小时
- `PERCO_DARCY`、`GW_RSVR` 等依赖坡度的模块行为异常

### 修复措施
1. 从 DEM.tif 用 `gdaldem slope` 重新计算坡度（度→tan(slope)）
2. 按 `0_SUBBASIN` mask 提取 68406 个有效 cell
3. 写入 GridFS，确保 `CELLSNUM=68406` 和 `INCLUDE_NODATA: "FALSE"`

### 关键陷阱
- `MongoGridFs::GetFile()` 按 `metadata.INCLUDE_NODATA` 过滤文件，缺失该字段会导致 `Load 0_SLOPE failed!`
- `CELLSNUM` 必须等于有效 cell 数（mask 内），不能等于完整栅格尺寸（419×293=122767）

### 验证
- 修复后 `0_SLOPE` 平均 0.405（tan），对应约 22° 坡度
- TimeToPeakError 从 220h 降至 65h

---

## AF-2. CH_DW 扩散波数值弥散

### 问题描述
原河道汇流模块 `CH_DW`（扩散波）在 300s × 30m 网格下产生严重数值弥散，进一步加剧峰现滞后。

### 修复措施
`config.fig` 中替换为 `IKW_CH`（运动波）。

### 代码修改
- `IKW_OL.cpp` 和 `IKW_CH.cpp` 中 `sSin` 增加 `Max(slope, 0.001f)` 下限保护，防止 alpha 趋于无穷

---

## AF-3. HJ Andrews 火山灰土壤参数文献支持

### 文献来源
- andrewsforest.oregonstate.edu/pubs/pdf/pub4972.pdf
- "Hydrologic Response to Landscape Structures at H.J. Andrews"

### 关键参数
| 参数 | 文献值 | 旧值 | 新值 |
|------|--------|------|------|
| 饱和水力传导度 Ks | >1000 mm/h（表层） | 1.5 mm/h | 15 mm/h（有效剖面值） |
| 孔隙度 | >65% | — | — |
| 2 月洪水机制 | rain-on-snow | 无融雪模块 | 仍缺失 SNO_SP |
| Manning n | 0.05–0.15（森林） | 0.05 | 0.08 |

### 分析
- 旧 `Conductivity=1.5 mm/h` 严重低估入渗，导致地表径流高估
- 但 `IKW_IF` 壤中流公式使用垂直 `ks` 近似水平流，对于高 Ks 土壤可能仍偏慢
- **缺失融雪模块（SNO_SP）** 是 2 月 rain-on-snow 事件的重要遗漏

---

## AF-3b. rain-on-snow 文献深入调研（2026-04-26）

### 关键文献

#### Jones & Perkins 2010 (Water Resources Research 46, W12512)
- **DOI**: 10.1029/2009WR008632
- **核心发现**: rain-on-snow 事件比纯降雨事件多输送 **75% 的水到土壤**。
- **大型流域 (>60 km²)**: >10 年一遇的 rain-on-snow 洪峰几乎是纯降雨洪峰的 **两倍**。
- **森林砍伐影响**: 采伐后小流域洪峰增加 10-20%，但大型流域的增幅更显著（同步融雪面积扩大）。

#### Jennings & Jones (pub4911, Andrews Forest)
- **核心发现**: 洪峰大小**与降水速率无关**，而与 **10 天累计降水 + 净雪层出流**有关。
- **极端 rain-on-snow "配方"**: 持续的缓慢融雪在雪层内产生近饱和区，雪层可能将降水的压力波直接传递到溪流。
- **研究流域**: WS8（21.4 ha，海拔 970-1180 m，平均坡度 25%）。

#### Mazurkiewicz et al. 2008 (Journal of Hydrology 354, 1-14)
- **核心发现**: 使用 SNOBAL 能量平衡模型分析 HJA 1996-2003 年。
- **辐射主导**: 辐射（而非湍流）是融雪能量平衡的最大贡献者。
- **rain-on-snow 占比**: 只占年融雪的 **10-20%**（80-90% 来自非 rain-on-snow 日），但每次事件的瞬时贡献巨大。

#### Andrews Forest Field Guide (field_mod6_floods.pdf)
- **所有大型洪水**均发生在 **11 月底至 2 月底**。
- **三个关键因素**:
  1. 最大降水量发生在有雪的时候。
  2. 森林砍伐增加雪层积累和融化速度（增幅 10-20%）。
  3. 子流域汇流和河道路由放大 rain-on-snow 洪峰。

### 对当前模型的启示

| 方面 | 文献结论 | 模型现状 | 差距 |
|------|---------|---------|------|
| 洪水机制 | 2 月洪水几乎全为 rain-on-snow | 无融雪模块 | 结构性缺失 |
| 洪峰驱动 | 总水量（降水+融雪）而非降水强度 | 依赖入渗/传导参数 | 物理机制不匹配 |
| 水量贡献 | rain-on-snow 多 75% 水到土壤 | 当前 PBIAS=-64%（水量高估）| 地下水退水过快掩盖了融雪缺失 |
| 同步性 | 雪层压力波同步传递到溪流 | 无雪层过程 | 无法模拟快速同步响应 |

### 结论
- **缺失 SNO_SP 是结构性问题**，但当前更紧迫的问题是地下水退水过快（PBIAS=-64%）。
- 即使加入融雪模块，如果地下水参数（GW0/KG）不正确，总水量可能进一步恶化。
- **建议优先级**: 先修复水量平衡（GW0/KG/Conductivity 调参或 DeepCoefficient），再考虑加入融雪模块。

---

## AF-4. 当前参数与指标

### 参数（2026-04-25）
```
MANNING,0.08,VC
GW0,80,VC
Kg,0.1,VC
MOIST_IN,0.85,VC
Conductivity,15,VC
```

### 指标（坡度修复后，参数调整前）
- NSE = -115.43
- PBIAS = -396.9%（严重高估）
- PeakError = +942.1%（模拟 108.89 vs 观测 10.45 m³/s）
- TimeToPeakError = 65.25 h

### 待验证
- 参数调整后（Conductivity 15, MANNING 0.08, MOIST_IN 0.85, GW0 80）的运行结果
