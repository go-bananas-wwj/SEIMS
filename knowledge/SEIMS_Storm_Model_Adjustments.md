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
