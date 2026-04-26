# SEIMS 模型修复记录

## 项目信息
- **项目**: SEIMS (Spatially Explicit Integrated Modeling System)
- **分支**: `revise-fxy` (lreis2415/SEIMS)
- **模型**: `demo_youwuzhen30m_model` (storm event)
- **平台**: Linux (Ubuntu)

---

## 修复概览

将 SEIMS 从 Windows 环境移植到 Linux 环境并修复运行崩溃，共涉及 **11 类问题、20+ 处代码修改**。

---

## 1. C++ 编译错误

### 问题
`ImplicitKinematicWave.cpp:369` 指针与标量比较导致编译失败。

### 修复
```cpp
// 修改前
if (m_streamLink[id] >= 0 && m_flowWidth[id] <= 0) {
// 修改后
if (m_streamLink[id] >= 0 && m_flowWidth[id][0] <= 0) {
```

**文件**: `seims/src/seims_main/modules/hydrology/IKW_OL/ImplicitKinematicWave.cpp`

---

## 2. 路径与配置文件

### 问题
原始 `preprocess.ini` 使用 Windows 路径（如 `D:\\data`），在 Linux 上无法工作。

### 修复
创建了 `preprocess_linux.ini`，将所有路径改为 Linux 绝对路径：
- `WORKSPACE_DIR = /workspace/SEIMS/data/youwuzhen/demo_youwuzhen30m_model/workspace`
- `DATA_DIR = /workspace/SEIMS/data/youwuzhen/data_prepare`
- 所有 `.exe` 后缀移除

**文件**: `data/youwuzhen/demo_youwuzhen30m_model/preprocess_linux.ini`

---

## 3. TauDEM 路径

### 问题
TauDEM 二进制文件分布在 `taudem/src` 和 `taudem/src_ext`，不在 PATH 中。

### 修复
在 `db_build_mongodb.py` 等模块调用前，将以下目录加入 PATH：
```bash
build/seims/bin/taudem/src
build/seims/bin/taudem/src_ext
```

---

## 4. pygeoc API 不匹配

### 问题
`pygeoc` 0.3.1 的 API 与 SEIMS 代码不兼容。

### 修复内容
| 文件 | 问题 | 修复 |
|------|------|------|
| `sd_delineation.py` | `DinfUtil.output_compressed_dinf()` 参数数量 | 传入 3 个参数 |
| `sd_delineation.py` | `dinfdistdown()` 需要布尔值 | 传入字符串 `'false'` |
| `sd_delineation.py` | `mfdmdflowdir()` 未找到 | 自定义 subprocess 调用 |
| `sd_delineation.py` | `watershed_delineation()` 不序列化 | 手动调用 `SerializeJSON()` |

---

## 5. mask_rasterio 纯 Python 实现

### 问题
C++ `mask_rasterio` 在处理不同坐标系/范围的输入/掩膜时产生全 NoData 输出。

### 修复
使用 GDAL (`gdal.Warp`) + MongoDB GridFS 实现了纯 Python 替代：
- **MASK 模式**: 读取文件 → 掩膜裁剪 → 输出 GeoTIFF
- **MASKDEC 模式**: 读取文件/GridFS → 重分类 → 写入 GridFS 子集
- **GridFS 读写**: BSON 元数据 + 二进制数据流

**文件**: `seims/utility/io_raster.py`

---

## 6. 索引越界错误

### 问题
预处理时 `CN2` 和 `runoff coefficient` 计算因输入数据范围错误而崩溃。

### 修复
在 `sp_landuse.py` 中添加边界检查：
```python
# CN2 (hydro group 1-4)
hg = int(hg)
if hg < 1 or hg > 4:
    return DEFAULT_NODATA

# Runoff coefficient (soil texture 1-12)
st = int(soil_texture)
if st < 1 or st > 12:
    return nodata_value2
```

**文件**: `seims/preprocess/sp_landuse.py`

---

## 7. 子进程 SIGHUP 崩溃

### 问题
Python `subprocess` 使用字符串命令在 Linux 下发送 SIGHUP 信号导致子进程异常终止。

### 修复
将所有字符串命令改为列表命令：
```python
# 修改前
UtilClass.run_command('%s/gpmetis %s %d' % (bin_dir, metis_input, n))
# 修改后
cmd_list = ['%s/gpmetis' % bin_dir, metis_input, str(n)]
UtilClass.run_command(cmd_list)
```

**影响文件**:
- `db_import_stream_parameters.py` (`gpmetis`)
- `db_build_mongodb.py` (`iuh`, `grid_layering`)
- `sd_connected_field.py` (`fieldpartition`)
- `sp_landuse.py` (`reclassify`)

---

## 8. 缺失的符号链接

### 问题
预处理需要调用 `gpmetis`、`iuh`、`grid_layering` 等工具，但二进制文件没有对应的可执行文件名。

### 修复
创建了符号链接：
```bash
ln -s metis/programs/gpmetis gpmetis
ln -s iuh/iuh iuh
ln -s grid_layering/grid_layering grid_layering
```

---

## 9. 预处理数据缺失

### 问题
- `db_build_mongodb.py` 导出 subbasin 栅格时缺少 `maskfile` 参数
- `hydro_climate_utility.py` 查询气象站点时 `MODE` 字段不存在

### 修复
```python
# maskfile 参数
mask_rasterio(cfg.seims_bin, ..., maskfile=cfg.spatials.subbsn, ...)

# MODE 字段缺失
dic.get(StationFields.mode, '')
```

---

## 10. `std::bad_array_new_length` 崩溃（核心问题）

### 现象
模型运行到 `Percolation` 模块后崩溃：
```
std::bad_array_new_length [main.cpp:105]
```

### 根因分析
1. `SOILTYPE.tif` 中有 **148 个 cell 的土壤类型值为 200**
2. `soil_properties_lookup.csv` 中只有 `[201, 202, 203, 204, 205]`，**没有 200**
3. `sp_soil.py` 重分类时，200 不在 lookup 表中，这些 cell 的土壤参数被设为 **-9999**
4. `0_SOILLAYERS` GridFS 文件中混入了 148 个 `-9999`
5. C++ `IKW_IF` 模块初始化数组时使用：`new float[m_nSoilLyrs[i]]`
6. 当 `m_nSoilLyrs[i] = -9999` 时，`new float[-9999]` 抛出 `std::bad_array_new_length`

### 修复
在 `soil_properties_lookup.csv` 中添加土壤类型 200 的参数（复制自 201）：
```csv
200,WNT,3,600,200-400-600,1.5-1.57-1.45,2.31-0.84-0.84,...
```

然后重新运行 `sp_extraction.py` 生成土壤参数。

**验证**: 修复后 `0_SOILLAYERS` 中 nodata 数量为 0，模型完整运行 57 秒无崩溃。

---

## 修复验证

### 预处理验证
```bash
cd seims/preprocess
python sp_extraction.py -ini /path/to/preprocess_linux.ini
# 成功完成，所有空间参数导入 MongoDB
```

### 模型运行验证
```bash
seims_omp -wp /workspace/SEIMS/data/youwuzhen/demo_youwuzhen30m_model \
  -thread 4 -fdir 2 -lyr 1 -host 127.0.0.1 -port 27017 \
  -cfg storm -sce 0 -id 0 -mode 1
```

**输出**:
```
[TIMESPAN] [SIMU][ALL] 56.887
```

模型成功完成全流域暴雨事件模拟（2015-09-19 08:45 ~ 2015-09-20 07:30，5 分钟步长）。

---

## 输出文件位置

```
data/youwuzhen/demo_youwuzhen30m_model/storm/OUTPUT_MFDMD_DOWNUP-0-/
├── Q.txt          # 总流量
├── QS.txt         # 地表径流
├── QI.txt         # 壤中流
├── SBQG.txt       # 地下水流
├── SBGS.txt       # 地下水深
└── param.cali     # 参数文件
```

---

## 附：关键数据检查命令

```python
# 检查 SOILLAYERS 是否有 nodata
python -c "
from pymongo import MongoClient
import struct
client = MongoClient('127.0.0.1', 27017)
db = client['demo_youwuzhen30m_model']
fs = db['SPATIAL.files'].find_one({'filename': '0_SOILLAYERS'})
chunks = db['SPATIAL.chunks'].find({'files_id': fs['_id']}).sort('n', 1)
data = b''.join(c['data'] for c in chunks)
values = struct.unpack('<' + 'd' * (len(data)//8), data)
print('nodata_count:', sum(1 for v in values if v == -9999))
print('unique:', set(values))
"
```
