# SEIMS Agent Task Plan

## Goal
构建可复用的 SEIMS 水文模型智能体工具链：拟合评估可视化、调参自动化、对话持久化、Planning-with-Files 工作流。

## Phases

### Phase 1: 对话持久化与上下文压缩
- [x] 创建 `seims/agent/core/session_logger.py`
- [x] 创建 `.kimi/session_logs/` 目录结构
- [ ] 实现上下文压缩规则（ContextCompactor）

### Phase 2: 拟合评估与可视化
- [x] 运行 Andrews_Forest storm 评估（Q.txt vs observed_Q_storm.csv）
- [x] 生成 `hydrograph_comparison.png`
- [x] 生成 `evaluation_report.md`
- [ ] 封装为 `seims-model-evaluation` skill

### Phase 3: Agent 工具链稳定化
- [ ] 修复 RunModelTool OMP 线程失控（注入 `OMP_NUM_THREADS`）
- [ ] 创建 `af_benchmark.yaml`（Andrews_Forest 专用 pipeline）
- [ ] 完善 ReportTool

### Phase 4: Planning-with-Files 工作流
- [x] 创建 `task_plan.md`
- [x] 创建 `findings.md`
- [x] 创建 `progress.md`
- [ ] 创建 `seims/agent/core/planning.py`（PlanningManager）

### Phase 5: 调参 Pipeline 与 Knowledge Base
- [ ] 创建 `af_recalibrate_storm.yaml`
- [ ] 定义参数范围（param.cali 扩展）
- [ ] 写入 Andrews_Forest 基准经验到 Knowledge Base
- [ ] 运行 NSGA2 校准（若评估不达标）

## Current Status

- **Phase 5B ready: propose STARTTIME fix + parameter adjustment, then re-run and re-evaluate.**
