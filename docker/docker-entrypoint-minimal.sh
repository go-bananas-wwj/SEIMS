#!/bin/bash
set -e

# SEIMS AF 最小复现环境入口脚本
# 不启动 MongoDB（由外部容器或宿主机提供）

echo "========================================"
echo "SEIMS Andrews Forest Repro Environment"
echo "========================================"

# 激活 conda 环境
source /venv/bin/activate

# 检查二进制
if [ -f "$SEIMS_BIN" ]; then
    echo "[OK] seims_omp binary: $SEIMS_BIN"
else
    echo "[ERROR] seims_omp binary not found at $SEIMS_BIN"
    exit 1
fi

# 检查 Python 环境
python --version

# 提示 MongoDB 连接信息
echo ""
echo "[INFO] Make sure MongoDB is accessible at mongodb://<host>:27017"
echo "[INFO] If using docker-compose, MongoDB should be at: mongodb://mongodb:27017"
echo ""

# 执行后续命令
exec "$@"
