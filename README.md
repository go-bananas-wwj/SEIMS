About {#mainpage}
=====================
## SEIMS: A modular and parallelized watershed modeling framework

Copyright (C) 2013-2025 [LREIS](http://www.lreis.ac.cn), [NJNU](http://en.njnu.edu.cn), and [LZU](http://www.lzu.edu.cn). All rights reserved.

* [SEIMS GitHub](https://github.com/lreis2415/SEIMS)
* SEIMS Documentations
  * [Archieved PDF version in English](SEIMS-UserManual.pdf)
  * Online versions:
  [English version](https://lreis2415.github.io/SEIMS/),
  [简体中文版](https://lreis2415.github.io/SEIMS/zh-cn/)

## Build Status

[![Build on Windows using MSVC](https://github.com/lreis2415/SEIMS/actions/workflows/Build_on_Windows.yml/badge.svg)](https://github.com/lreis2415/SEIMS/actions/workflows/Build_on_Windows.yml)
[![Build on Ubuntu using GCC](https://github.com/lreis2415/SEIMS/actions/workflows/Build_on_Linux.yml/badge.svg)](https://github.com/lreis2415/SEIMS/actions/workflows/Build_on_Linux.yml)
[![Build on macOS using AppleClang](https://github.com/lreis2415/SEIMS/actions/workflows/Build_on_macOS.yml/badge.svg)](https://github.com/lreis2415/SEIMS/actions/workflows/Build_on_macOS.yml)

## Brief Introduction

The **Spatially Explicit Integrated Modeling System** (**SEIMS**),
is a lightweight, modular, and parallelized watershed modeling framework,
that focusing on build and perform watershed process models in a plug-and-play way, and
conduct scenario optimization of watershed best management practices (BMPs).

SEIMS is implemented using standard C++ and Python to be cross-platform compatible.
SEIMS uses [CMake](https://cmake.org) to manage the entire project for compatibility
on mainstream compilation environments.
The compiled C++ programs include the SEIMS main programs (the OpenMP version and the
MPI&OpenMP version), SEIMS module library (i.e., dynamic/shared libraries), and
executable programs for data preprocessing.
Python is used for utility tools including data preprocessing, calibration,
sensitivity analysis, scenario analysis, and so on.

SEIMS contains several module categories, include
**Hydrology, Erosion, Nutrient, Plant Growth, BMP Management**, etc.
Algorithms are integrated from SWAT, LISEM, WetSpa Extension, DHSVM, CASC2D, etc.

SEIMS is still being developing and any constructive feedback
(issues or push requests) will be welcome and appreciated.

## Installation
Users are highly recommended to take a look at the automatic workflow of installation and testing of SEIMS on Windows, Linux, and macOS through GitHub actions. The configuration yml scripts are located in `SEIMS/.github/workflows`.
The detailed instruction for installing SEIMS can be found [here](https://lreis2415.github.io/SEIMS/download_installation.html).

## Selected peer-reviewed papers

### Watershed modeling framework

+ Zhu, L.-J., Liu, J., Qin, C.-Z., Zhu, A-X., **2019**.
[A modular and parallelized watershed modeling framework](http://www.sciencedirect.com/science/article/pii/S1364815218309241).
_Environmental Modelling & Software_ 122, 104526.
+ Liu, J., Zhu, A-X., Qin, C.-Z., Wu, H., Jiang, J., **2016**.
[A two-level parallelization method for distributed hydrological models](http://dx.doi.org/10.1016/j.envsoft.2016.02.032).
_Environmental Modelling & Software_ 80: 175–184.
+ Liu, J., Zhu, A-X., Liu, Y., Zhu, T., Qin, C.-Z., **2014**.
[A layered approach to parallel computing for spatially distributed hydrological modeling](http://dx.doi.org/10.1016/j.envsoft.2013.10.005).
_Environmental Modelling & Software_ 51: 221–227.
+ Liu, J., Zhu, A-X., Qin, C.-Z., **2013**.
[Estimation of theoretical maximum speedup ratio for parallel computing of grid-based distributed hydrological models](https://doi.org/10.1016/j.cageo.2013.04.030).
_Computers & Geosciences_ 60: 58–62.

### Scenario optimization of BMPs

+ Shen, S., Qin, C.-Z., Zhu, L.-J., Zhu, A-X. **2023**.
[Optimizing the implementation plan of watershed best management practices with time-varying effectiveness under stepwise investment](https://doi.org/10.1029/2022WR032986).
_Water Resources Research_ 59(6), e2022WR032986.
+ Zhu, L.-J., Qin, C.-Z., and Zhu, A-X. **2021**.
[Spatial Optimization of Watershed Best Management Practice Scenarios Based on Boundary-Adaptive Configuration Units](https://doi.org/10.1177/0309133320939002).
_Progress in Physical Geography: Earth and Environment_ 45(2): 207–227.
+ Zhu, L.-J., Qin, C.-Z., Zhu, A-X., Liu, J., Wu, H., **2019**.
[Effects of different spatial configuration units for the spatial optimization of watershed best management practice scenarios](https://doi.org/10.3390/w11020262).
_Water_ 11(2), 262.
+ Qin, C.-Z., Gao, H.-R., Zhu, L.-J., Zhu, A-X., Liu, J.-Z., Wu, H., **2018**.
[Spatial optimization of watershed best management practices based on slope position units](https://doi.org/10.2489/jswc.73.5.504).
_Journal of Soil and Water Conservation_ 73(5): 504–517.
+ Wu, H., Zhu, A-X., Liu, J., Liu, Y., Jiang, J., **2018**.
[Best Management Practices Optimization at Watershed Scale: Incorporating Spatial Topology among Fields](https://doi.org/10.1007/s11269-017-1801-8).
_Water Resource Management_ 32: 155–177.


### Data sets

+ Liu, J., Fang, P., Que, Y., Zhu, L.-J., Duan, Z., Tang, G., Liu, P., Ji, M., Liu, Y., **2022**. [A dataset of lake-catchment characteristics for the Tibetan Plateau](https://doi.org/10.5194/essd-14-3791-2022). Earth Syst. Sci. Data, 14: 3791–3805.


## Recent Changes (2026-05)

本次更新聚焦于 **Andrews Forest 流域暴雨模型（Storm Mode）的参数校准、关键 Bug 修复与泛化性验证**。详细文档见项目内以下目录：

| 文档路径 | 内容 |
|----------|------|
| `challenges/GENERALIZATION_TEST/VALIDATION_SUMMARY.md` | 参数泛化性验证完整报告（Phase 1 多事件 + Phase 2 长序列） |
| `challenges/GENERALIZATION_TEST/FULLSEQ_JANAPR_v2_report.md` | 长序列（2015-01-01 ~ 04-24）评估报告 |
| `knowledge/SEIMS_Storm_Model_Adjustments.md` | 模型调整历史与关键发现 |
| `DOCX/SEIMS_FIXES.md` | 已修复 Bug 清单（Q.txt 追加模式、CONDUCTIVITY 强制覆盖、MOIST_IN 初始化等） |
| `DOCX/IMPROVEMENT_PLAN_v2.md` | 改进计划与待办事项 |
| `AGENTS.md` | 项目级 Agent 规范（含 MongoDB 生命周期、模型运行命令、参数加载规则等） |

### 主要变更摘要

1. **C++ 核心 Bug 修复**
   - `PrintInfo.cpp`：Q.txt 输出改为 truncate 模式，解决重复追加问题
   - `GW_RSVR`：修复水质量守恒、数组越界
   - `IKW_IF`：修复 poreIndex 除零崩溃
   - `PERCO_DARCY`：修复内存泄漏

2. **物理过程调整**
   - `IKW_IF`：恢复 linear moisture scaling 用于优先流
   - `SUR_SGA`：重构渗透逻辑，保留 surplus 并支持 infilFactor 缩放
   - `IKW_OL`：MANNING 除以 speedFactor 以提高坡面流速

3. **数据修复**
   - `0_SLOPE` 坡度 GridFS 数据从 DEM 重新计算（平均坡度 0.0011 → 0.405 rad）
   - `db_import_precipitation.py`：自动检测 intensity 文件名，避免降水单位错误转换

4. **参数优化（Andrews Forest Storm）**
   - 最佳参数组合：`ANISOTROPY=32, CH_N=0.85, CONDUCTIVITY=15, MOIST_IN=0.58, MANNING=0.03, KI=0.007, KG=0.1, GW0=0.5`
   - Feb Event 校准基准：NSE=0.7489, TTP=8.75h, PBIAS=-4.95%

5. **Docker 复现环境**
   - `docker/Dockerfile.repro`：一键构建包含 C++ 编译产物 + pyseims 环境的复现镜像
   - `docker-compose.repro.yml`：一键启动容器（需挂载 data/ 和 mongo_data/）

### Docker 复现（最小化环境）

> **镜像地址**：`ghcr.io/go-bananas-wwj/seims-af-repro-minimal:latest`
>
> 由 GitHub Actions 自动构建，只包含 SEIMS 运行时的最小依赖（C++ 二进制 + Python 环境），**不含 MongoDB 服务器**。

#### 前置条件

1. 安装 [Docker](https://docs.docker.com/get-docker/) + [Docker Compose](https://docs.docker.com/compose/install/)
2. 克隆本仓库并切换到 `validation-2026-05-07` 分支：
   ```bash
   git clone git@github.com:go-bananas-wwj/SEIMS.git
   cd SEIMS
   git checkout validation-2026-05-07
   ```
3. 准备 MongoDB 数据目录（或空目录用于新导入）：
   ```bash
   mkdir -p mongo_data
   ```

#### 方式一：直接拉取镜像运行（推荐）

```bash
# 1. 拉取镜像
docker pull ghcr.io/go-bananas-wwj/seims-af-repro-minimal:latest

# 2. 启动 MongoDB + SEIMS 容器（使用 docker-compose）
docker compose -f docker-compose.repro.yml up -d

# 3. 进入 SEIMS 容器
docker compose -f docker-compose.repro.yml exec seims-af bash

# 4. 在容器内运行模型
cd /workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model
seims_omp -wp . -cfg storm -mode 1 -fdir 0 -lyr 1 -thread 4

# 5. 评估结果
PYTHONPATH=/workspace/SEIMS/seims python3 \
  /workspace/SEIMS/seims/agent/tools/af_evaluate.py \
  /workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/Q.txt \
  /workspace/SEIMS/data/Andrews_Forest/data_prepare/observed/observed_Q_storm.csv 1 \
  /workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model/storm/OUTPUT_D8_DOWNUP--/
```

#### 方式二：本地构建镜像

如果镜像尚未构建或需要修改：

```bash
# 构建最小化镜像（多阶段，最终只含运行时）
docker build -f docker/Dockerfile.repro-minimal -t seims-af-repro-minimal:latest .

# 单独启动 MongoDB
docker run -d --name mongo -v $(pwd)/mongo_data:/data/db -p 27017:27017 mongo:7

# 运行 SEIMS 容器并连接 MongoDB
docker run -it \
  -v $(pwd)/data/Andrews_Forest:/workspace/SEIMS/data/Andrews_Forest:ro \
  -v $(pwd)/challenges:/workspace/SEIMS/challenges \
  --link mongo:mongodb \
  seims-af-repro-minimal:latest
```

#### 参数复现

当前最佳参数已写入 MongoDB `PARAMETERS_SPEC`（`TASK=SingleRun`），运行模型时自动加载：

```
ANISOTROPY=32, CH_N=0.85, CONDUCTIVITY=15, MOIST_IN=0.58,
MANNING=0.03, KI=0.007, KG=0.1, GW0=0.5, FAST_RATIO=1.0,
MACROPORE_FACTOR=21, OL_SPEED_FACTOR=0.5
```

如需重新导入参数：
```bash
cd /workspace/SEIMS
PYTHONPATH=seims python3 -c "from preprocess.main import ImportCalibratedParameters; ImportCalibratedParameters()" \
  -ini data/Andrews_Forest/demo_AndrewsForest30m_model/preprocess_linux.ini
```

#### 镜像说明

| 特性 | 说明 |
|------|------|
| 基础镜像 | `debian:bookworm-slim` (~30MB) |
| C++ 编译 | 多阶段构建，最终镜像**不含** gcc/cmake |
| Python 环境 | `conda-pack` 精简版，仅含运行时依赖 |
| MongoDB | **不包含**，需外部容器或宿主机提供 |
| 数据挂载 | 运行时通过 `-v` 挂载 `data/` 和 `mongo_data/` |
| 预期大小 | ~400-600MB |

## Support

SEIMS is an open source software. Support is provided through the Github issues and Email of present developers.

+ Issues: https://github.com/lreis2415/SEIMS/issues
+ Emails of present developers:
  + Dr. Liang-Jun Zhu (zlj@lreis.ac.cn)
  + Prof. Junzhi Liu (liujunzhi@lzu.edu.cn)

