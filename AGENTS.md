# SEIMS Agent Instructions

## Scope & routing
- Root `AGENTS.md` covers project-wide tooling and landmines.
- Basin-specific guidance (e.g., youwuzhen, Andrews Forest) belongs in `data/<basin>/AGENTS.md` or `knowledge/`.
- `seims/agent/` has its own agent framework; modify its `AGENTS.md` only for tool/pipeline changes.

## Non-discoverable commands

### MongoDB lifecycle (critical)
- MongoDB data lives in `/workspace/seims-dev/mongo_data` (WiredTiger, originally from Docker `mongo:7`).
- **Start**: `mongod --dbpath /workspace/seims-dev/mongo_data --fork --logpath /var/log/mongod.log --bind_ip 127.0.0.1`
  - If `WiredTiger.lock: Device or resource busy`, delete the lock file: `rm /workspace/seims-dev/mongo_data/WiredTiger.lock`
  - The data dir was created by UID 999 (Docker mongo); new `mongodb` user is UID 106. Run as root or `chown -R 106:112`.
- **No systemd** in this container; do not use `systemctl start mongod`.

### Model execution
- C++ binary: `build/seims/bin/seims_project/seims_omp`
- Storm mode run example:
  ```bash
  cd data/Andrews_Forest/demo_AndrewsForest30m_model
  /workspace/SEIMS/build/seims/bin/seims_project/seims_omp \
    -modeldir /workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model \
    -cfgname storm -simu_mode 1 -fdir_mtd 0 -lyr_mtd 1 -nthread 4
  ```
- Output lands in `storm/OUTPUT_D8_<LYRMTD>--/` (auto-named). `af_evaluate.py` auto-detects the latest.

### Python environment
- Always use `pyseims` conda env (already active at `/opt/conda/envs/pyseims`).
- `pygeoc` must be ≥0.3.6 from GitHub master. The conda-shipped 0.3.1 lacks `TauDEMExtFiles` and breaks preprocessing.
  ```bash
  pip install --upgrade "https://github.com/lreis2415/PyGeoC/archive/master.zip"
  ```

## Landmines / do-not-touch areas

### 1. param.cali does NOT auto-load into MongoDB
- `seims_omp` reads calibration values from MongoDB `PARAMETERS_SPEC`, not from `storm/param.cali`.
- After editing `param.cali`, you **must** call `ImportCalibratedParameters()` (Python API) or the next run uses stale parameters.

### 2. Precipitation unit trap (storm mode)
- **youwuzhen** `pcp_5min.csv`: values are **mm/5min** (accumulated per timestep). Preprocess script auto-converts to mm/h (×12) for timestep < 3600.
- **Andrews Forest** `pcp_Intensity_5min.csv`: values are **mm/h** (intensity). The preprocess script detects `intensity` in filename and skips conversion. Do not manually multiply.
- Manually editing MongoDB `DATA_VALUES` after import is fragile; prefer fixing the CSV and re-importing.

### 3. Andrews Forest meteo_daily.csv is corrupted
- The checked-in `data/Andrews_Forest/data_prepare/climate/meteo_daily.csv` contains **youwuzhen** data (1995–). It was accidentally overwritten.
- **Regenerate** from `meteo_storm.csv` (daily aggregation) before any preprocessing; do not use the file as-is.

### 4. GridFS NODATA values cause NaN cascades
- `0_POROSITY` with `0.0` → PERCO_DARCY division by zero → NaN propagates through GW_RSVR → CH_DW → all outputs.
- `0_CLAY` / `0_SAND` with `-9999` → `CalPow(-9999, 2)` overflow in Green-Ampt → `inf` → NaN.
- If you see **all `-nan` outputs**, check these GridFS fields first and replace nodata with small positive defaults (e.g., Porosity=0.001, Clay/Sand=0.0).

### 5. Peak timing lag is structural, not parametric
- For Andrews Forest storm event, peak-time error stays ~56 h regardless of MANNING (0.04–0.15), Conductivity (2–8), or GW0 (50–500).
- Candidate root causes (from literature + code review):
  - IKW_IF interflow velocity too slow for macropore-dominated volcanic soils.
  - Missing snowmelt module (SNO_SP) — February Oregon floods are rain-on-snow.
  - CH_DW diffusive-wave numerical dispersion at 300 s × 30 m grid.
- Do not burn compute on brute-force parameter sweeps expecting to fix timing.

## Task-specific constraints

### Preprocessing a new basin
1. Ensure MongoDB is running.
2. Check `preprocess_linux.ini` paths are Linux-style (the repo has Windows paths in some checked-in models).
3. Run `PYTHONPATH=seims python3 -c "from preprocess.main import workflow; workflow()"` from repo root with `-ini` pointed correctly.
4. After import, verify `SPATIAL.files` has no `-9999` in critical fields (Porosity, Clay, Sand, SoilDepth).

### Calibration workflow
1. Edit `storm/param.cali`.
2. Import to MongoDB via Python (`ImportCalibratedParameters`).
3. Run model.
4. Evaluate with `seims/agent/tools/af_evaluate.py` (auto-detects latest OUTPUT).
5. If NSE < 0 after benchmark, inspect hydrograph shape before launching NSGA-II — a broken input data issue will not be fixed by calibration.

### Git discipline for module swaps
- The team requires git-commit before/after every `config.fig` module replacement (e.g., CH_DW → IKW_CH).
- Pattern: `git commit -m "Before replacing CH_DW with IKW_CH"`, edit, `git commit -m "Replace CH_DW with IKW_CH"`.

## 语言与沟通偏好
- **所有思考、标注和回复必须使用中文。**
- 用户明确要求：用中文回答，之后的思考和标注都写成中文。
- 代码注释、git commit message、文档撰写等也优先使用中文，除非项目已有明确的英文规范。

## 工作规范

### Git 同步要求（强制）
- **每次修改代码或配置前，必须先执行 `git commit`**，保存当前状态。
- **修改完成后，立即执行 `git commit`**，记录变更内容。
- Commit message 使用中文，格式示例：
  - `git commit -m "调整 MANNING 参数从 0.05 到 0.08"`
  - `git commit -m "修复 IKW_IF 中 macropore flow 的流速计算"`
- 这确保了任何参数或代码调整都可以快速回溯。

### 网络搜索策略
- 遇到以下情况时，**优先使用网络搜索工具**查找解决方案：
  - 模块物理机制不确定（如融雪模块 SNO_SP 的参数设置）
  - 数值方法有疑惑（如扩散波 vs 运动波的适用条件）
  - 流域水文特征需要文献支持（如 Andrews Forest 的 rain-on-snow 机制）
  - 代码行为与预期不符，且无法从现有代码中推断原因
- 搜索后将关键结论写入 `findings.md`，并将引用来源记录到 `knowledge/SEIMS_Storm_Model_Adjustments.md`。

### 效果评估标准
- 每次参数调整或代码修改后，必须运行模型并计算以下指标：
  - **NSE**（纳什效率系数）：目标 > 0.5（良好），> 0.75（优秀）
  - **PBIAS**（相对偏差）：目标 |PBIAS| < 15%
  - **PeakError**（洪峰误差）：目标 < 20%
  - **TimeToPeakError**（峰现时间误差）：目标 < 12h（AF 流域物理响应约 16h）
- 评估脚本：`seims/agent/tools/af_evaluate.py`
