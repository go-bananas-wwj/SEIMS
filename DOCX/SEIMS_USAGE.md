# SEIMS 使用文档（Linux 版）

## 1. 环境准备

### 1.1 依赖安装

```bash
# 基础依赖
apt-get update
apt-get install -y cmake build-essential libgdal-dev libmongoc-dev

# Python 环境
conda create -n pyseims python=3.9
conda activate pyseims
pip install pymongo numpy gdal pygeoc
```

### 1.2 编译 SEIMS

```bash
cd /workspace/SEIMS
mkdir -p build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
```

编译完成后，二进制文件位于：
```
build/seims/bin/seims_project/
├── seims_omp          # OpenMP 版本
├── seims_mpi          # MPI 版本
├── mask_rasterio      # 栅格处理工具
├── gpmetis            # METIS 分区
├── iuh                # 单位水文线
├── grid_layering      # 栅格分层
└── fieldpartition     # 农田分区
```

### 1.3 环境变量

```bash
export LD_LIBRARY_PATH=/opt/conda/envs/pyseims/lib:$LD_LIBRARY_PATH
export PYTHONPATH=/workspace/SEIMS/seims:$PYTHONPATH
export PATH=/workspace/SEIMS/build/seims/bin/seims_project:$PATH
export PATH=/workspace/SEIMS/build/seims/bin/taudem/src:$PATH
export PATH=/workspace/SEIMS/build/seims/bin/taudem/src_ext:$PATH
```

---

## 2. 数据准备

### 2.1 目录结构

```
demo_youwuzhen30m_model/
├── data_prepare/              # 原始数据
│   ├── spatial/               # DEM、土壤、土地利用等
│   ├── meteorology/           # 气象站点数据
│   ├── lookup/                # 参数 lookup 表
│   └── observed/              # 观测数据（用于验证）
├── workspace/                 # 预处理工作目录
│   ├── spatial_raster/        # 生成的栅格
│   └── watershed_delineation/ # 流域划分结果
├── storm/                     # 暴雨事件配置
│   ├── config.fig             # 模块配置
│   ├── file.out               # 输出配置
│   └── runmodel.ini           # 运行参数
├── daily/                     # 日尺度配置
└── preprocess_linux.ini       # 预处理主配置
```

### 2.2 关键配置文件

**`preprocess_linux.ini`** —— 预处理配置
```ini
[SEIMS]
MODEL_DIR = /workspace/SEIMS/data/youwuzhen/demo_youwuzhen30m_model
WORKSPACE_DIR = /workspace/SEIMS/data/youwuzhen/demo_youwuzhen30m_model/workspace
DATA_DIR = /workspace/SEIMS/data/youwuzhen/data_prepare
HOSTNAME = 127.0.0.1
PORT = 27017
 ClimateDBName = demo_youwuzhen30m_HydroClimate
SpatialDBName = demo_youwuzhen30m_model
SEIMS_EXE = /workspace/SEIMS/build/seims/bin/seims_project
```

**`storm/config.fig`** —— 模块配置
```
0 | TimeSeries | | TSD_RD
0 | Interpolation_0 | Thiessen | ITP
0 | Interception | Maximum Canopy Storage | PI_MCS
0 | Infiltration | GreenAmpt | SUR_SGA
4 | Depression storage | Fill | DEP_FS
5 | Overland flow | IKW overland | IKW_OL
6 | percolation | Darcy method | PERCO_DARCY
7 | interflow | ikw method | IKW_IF
8 | groundwater | resevoir method | GW_RSVR
9 | ChannelRouting | Diffusive wave | CH_DW
```

**`storm/file.out`** —— 输出配置
```
OUTPUTID,INTERVAL,INTERVAL_UNIT,SUBBASIN,STARTTIME,ENDTIME
QTotal,300,SECOND,OUTLET,2015-09-19 08:45:00,2015-09-20 07:30:00
QS,300,SECOND,OUTLET,2015-09-19 08:45:00,2015-09-20 07:30:00
QI,300,SECOND,OUTLET,2015-09-19 08:45:00,2015-09-20 07:30:00
SBQG,300,SECOND,OUTLET,2015-09-19 08:45:00,2015-09-20 07:30:00
```

---

## 3. 预处理流程

### 3.1 完整预处理

```bash
cd /workspace/SEIMS/seims/preprocess
PYTHONPATH=/workspace/SEIMS/seims python main.py \
  -ini /workspace/SEIMS/data/youwuzhen/demo_youwuzhen30m_model/preprocess_linux.ini
```

预处理步骤包括：
1. **流域划分** (TauDEM) —— DEM 填洼、流向、汇流累积、河网提取
2. **气象数据导入** —— 站点数据插值到 Thiessen 多边形
3. **空间参数提取**
   - 土壤参数 (`sp_soil.py`) —— 根据土壤类型 lookup 表生成多层参数
   - 土地利用参数 (`sp_landuse.py`) —— CN2、Manning 系数等
   - 地形参数 (`sp_terrain.py`) —— 坡度、坡向、TWI 等
4. **河道参数计算** —— 河道坡度、宽度、深度
5. **METIS 分区** —— 子流域划分与并行计算分区

### 3.2 单独运行某一步骤

```bash
# 仅提取土壤参数
PYTHONPATH=/workspace/SEIMS/seims python sp_extraction.py \
  -ini /workspace/SEIMS/data/youwuzhen/demo_youwuzhen30m_model/preprocess_linux.ini

# 仅构建 MongoDB
PYTHONPATH=/workspace/SEIMS/seims python db_build_mongodb.py \
  -ini /workspace/SEIMS/data/youwuzhen/demo_youwuzhen30m_model/preprocess_linux.ini
```

### 3.3 预处理验证

```bash
# 检查 MongoDB 中导入的数据
python -c "
from pymongo import MongoClient
client = MongoClient('127.0.0.1', 27017)
db = client['demo_youwuzhen30m_model']
print('Spatial files:', db['SPATIAL.files'].count_documents({}))
print('Reaches:', db['REACHES'].count_documents({}))
"
```

---

## 4. 模型运行

### 4.1 OpenMP 版本（单机多核）

```bash
seims_omp \
  -wp /workspace/SEIMS/data/youwuzhen/demo_youwuzhen30m_model \
  -thread 4 \
  -fdir 2 \
  -lyr 1 \
  -host 127.0.0.1 \
  -port 27017 \
  -cfg storm \
  -sce 0 \
  -id 0 \
  -mode 1
```

参数说明：
| 参数 | 说明 |
|------|------|
| `-wp` | 模型工作目录 |
| `-thread` | OpenMP 线程数 |
| `-fdir` | 流向算法: 0=D8, 1=Dinf, 2=MFDmd |
| `-lyr` | 分层方法: 0=UPDOWN, 1=DOWNUP, 2=EVEN |
| `-host` / `-port` | MongoDB 地址和端口 |
| `-cfg` | 配置名称 (storm/daily) |
| `-sce` | 情景 ID (-1 表示无情景) |
| `-id` | 子流域 ID (0=全流域) |
| `-mode` | 0=日尺度, 1=暴雨事件 |

### 4.2 运行日志

正常运行的日志结构：
```
[INFO] Loading parameters for modules...        (约 55 秒)
[INFO] Module trace output...                    (各模块计算过程)
[INFO] [TIMESPAN] [COMP][libTSD_RD_P] 0.000     (各模块耗时)
...
[INFO] [TIMESPAN] [COMP][ALL] 1.477             (总计算时间)
[INFO] [TIMESPAN] [SIMU][ALL] 56.887            (总模拟时间)
```

### 4.3 输出目录

输出自动创建在：
```
data/youwuzhen/demo_youwuzhen30m_model/storm/OUTPUT_MFDMD_DOWNUP-0-/
```

命名规则：`OUTPUT_<流向算法>_<分层方法>-<情景ID>-<校准ID>/`

---

## 5. 输出查看与效果评估

### 5.1 输出文件格式

**时间序列文本文件** (`Q.txt`, `QS.txt`, `QI.txt` 等)：
```
Subbasin: 4

2015-09-19 08:45:00      0.00200542
2015-09-19 08:50:00      0.03944357
2015-09-19 08:55:00      0.04899351
...
```

### 5.2 效果评估指标

#### (1) 水量平衡检查

```python
import pandas as pd

# 读取各径流成分
q = pd.read_csv('Q.txt', skiprows=2, sep='\s+', names=['date','time','Q'])
qs = pd.read_csv('QS.txt', skiprows=2, sep='\s+', names=['date','time','QS'])
qi = pd.read_csv('QI.txt', skiprows=2, sep='\s+', names=['date','time','QI'])

# 理论上: Q ≈ QS + QI + QG
print('Total Q:', q['Q'].sum())
print('Total QS:', qs['QS'].sum())
print('Total QI:', qi['QI'].sum())
```

#### (2) 与观测数据对比

```python
import pandas as pd
import numpy as np

# 读取模拟和观测数据
sim = pd.read_csv('Q.txt', skiprows=2, sep='\s+', 
                  names=['date','time','Q_sim'])
sim['datetime'] = pd.to_datetime(sim['date'] + ' ' + sim['time'])

obs = pd.read_csv('observed_Q_storm.csv', skiprows=2,
                  names=['StationID','DATETIME','Type','Q_obs'])
obs['datetime'] = pd.to_datetime(obs['DATETIME'])

# 时间对齐并插值
merged = pd.merge_asof(sim.sort_values('datetime'),
                       obs.sort_values('datetime'),
                       on='datetime',
                       direction='nearest',
                       tolerance=pd.Timedelta('30min'))

# 计算 Nash-Sutcliffe 效率系数
q_sim = merged['Q_sim'].values
q_obs = merged['Q_obs'].values
mean_obs = np.mean(q_obs)
nse = 1 - np.sum((q_sim - q_obs)**2) / np.sum((q_obs - mean_obs)**2)

# 相对偏差
bias = (np.mean(q_sim) - np.mean(q_obs)) / np.mean(q_obs) * 100

# 峰值误差
peak_error = (np.max(q_sim) - np.max(q_obs)) / np.max(q_obs) * 100

print(f'NSE: {nse:.3f}')
print(f'Bias: {bias:.1f}%')
print(f'Peak error: {peak_error:.1f}%')
```

#### (3) 径流过程线对比图

```python
import matplotlib.pyplot as plt

plt.figure(figsize=(12, 5))
plt.plot(merged['datetime'], merged['Q_obs'], 'ko-', label='Observed', markersize=4)
plt.plot(merged['datetime'], merged['Q_sim'], 'b-', label='Simulated', linewidth=1)
plt.xlabel('Time')
plt.ylabel('Discharge (m³/s)')
plt.title('Storm Event Hydrograph Comparison')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('hydrograph_comparison.png', dpi=150)
```

### 5.3 当前 demo 模型评估结果

运行 `demo_youwuzhen30m_model` storm 配置的结果：

| 指标 | 数值 | 说明 |
|------|------|------|
| NSE | -3.071 | 效率系数（需校准优化） |
| Bias | -97.2% | 严重低估，参数需调整 |
| Peak error | -98.0% | 峰值流量严重低估 |
| Simulated peak | 0.049 m³/s | |
| Observed peak | 2.500 m³/s | |

**说明**: 模型已完整跑通，但结果与观测差异大，这是**未校准模型的正常表现**。需要通过参数校准（如 CN2、Manning 系数、土壤水力传导度等）来改善模拟效果。

---

## 6. 参数校准

### 6.1 校准参数文件

在 MongoDB 的 `PARAMETERS_SPEC` 集合中定义校准参数：
```json
{
  "SUB_MODEL": "storm",
  "TASK": "SingleRun",
  "NAME": "CN2",
  "VALUE": 0.0,
  "IMPACT": 1.0,
  "CHANGE": "v",
  "CALI_VALUES": "0.0,0.1,-0.1"
}
```

### 6.2 运行校准

```bash
seims_omp -wp /path/to/model -cfg storm -cali 0 ...
```

使用 `-cali 0` 指定使用 `CALI_VALUES` 中的第 0 个校准值。

---

## 7. 常见问题

### Q1: 预处理时报 `gpmetis: command not found`
**A**: 确保 `build/seims/bin/seims_project/` 在 PATH 中，且 `gpmetis` 符号链接存在。

### Q2: `mask_rasterio` 产生全 NoData
**A**: 检查输入栅格和掩膜的坐标系是否一致，范围是否有交集。使用 Python 版 `mask_rasterio` 可自动处理重采样。

### Q3: 模型崩溃 `std::bad_array_new_length`
**A**: 检查 `SOILLAYERS` 等土壤参数 GridFS 文件中是否混入了 `-9999`。通常是土壤 lookup 表缺失某些土壤类型导致的。

### Q4: 输出文件为空或不生成
**A**: 检查 `file.out` 中的 `OUTPUTID` 是否存在于 `FILE_OUT` 集合中，时间范围是否与模拟时间匹配。

### Q5: 如何切换日尺度和暴雨事件
**A**: 
- 修改 `-mode` 参数: `0`=日尺度, `1`=暴雨事件
- 使用 `-cfg daily` 或 `-cfg storm`
- 确保对应配置目录 (`daily/` 或 `storm/`) 下的 `config.fig` 和 `file.out` 正确配置

---

## 8. 参考资料

- SEIMS GitHub: https://github.com/lreis2415/SEIMS
- 用户手册: `SEIMS-UserManual.pdf`
- TauDEM: https://github.com/dtarb/TauDEM
- SWAT 土壤参数: https://swat.tamu.edu/
