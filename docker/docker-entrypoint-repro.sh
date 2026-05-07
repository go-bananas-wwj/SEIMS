#!/bin/bash
set -e

MONGO_DATA=${MONGO_DATA:-/workspace/seims-dev/mongo_data}
MONGO_LOG=${MONGO_LOG:-/var/log/mongod.log}

# 启动 MongoDB（如果数据目录存在）
if [ -d "$MONGO_DATA" ]; then
    echo "[entrypoint] Starting MongoDB with data dir: $MONGO_DATA"
    # 处理 WiredTiger.lock 占用问题
    if [ -f "$MONGO_DATA/WiredTiger.lock" ]; then
        rm -f "$MONGO_DATA/WiredTiger.lock"
    fi
    mongod --dbpath "$MONGO_DATA" --fork --logpath "$MONGO_LOG" --bind_ip 0.0.0.1
    echo "[entrypoint] MongoDB started."
else
    echo "[entrypoint] WARNING: MongoDB data dir not found at $MONGO_DATA"
    echo "[entrypoint] Please mount your mongo_data volume, e.g.:"
    echo "  docker run -v /path/to/mongo_data:/workspace/seims-dev/mongo_data ..."
fi

# 激活 conda 环境
source /opt/conda/etc/profile.d/conda.sh
conda activate pyseims

# 执行后续命令
exec "$@"
