#!/usr/bin/env python3
"""独立导入param.cali到MongoDB PARAMETERS_SPEC，支持自定义task_name。"""
import sys
import os
from pymongo import MongoClient

# SEIMS相关导入
sys.path.insert(0, '/workspace/SEIMS/seims')
from preprocess.text import DBTableNames, ModelCfgFields, ModelParamFields
from utility.io_plain_text import read_data_items_from_txt
from preprocess.config import parse_ini_configuration


def import_param_spec(model_dir, cfg_name, task_name, mongo_host='127.0.0.1', mongo_port=27017):
    """Read param.cali and import to MongoDB PARAMETERS_SPEC for given task_name."""
    # 读取模型配置获取数据库名
    ini_file = os.path.join(model_dir, 'preprocess_linux.ini')
    if not os.path.exists(ini_file):
        ini_file = os.path.join(model_dir, 'preprocess.ini')
    db_name = None
    with open(ini_file, 'r') as f:
        for line in f:
            line = line.strip()
            if line.lower().startswith('spatialdbname'):
                db_name = line.split('=')[-1].strip()
                break
    if not db_name:
        raise ValueError(f"Cannot find SpatialDBName in {ini_file}")

    # 读取param.cali
    cali_file = os.path.join(model_dir, cfg_name, 'param.cali')
    if not os.path.exists(cali_file):
        raise FileNotFoundError(f"param.cali not found: {cali_file}")

    cali_items = read_data_items_from_txt(cali_file)
    if not cali_items or len(cali_items) < 2:
        raise ValueError("param.cali is empty or invalid")

    # 连接MongoDB
    client = MongoClient(mongo_host, mongo_port)
    db = client[db_name]
    param_coll = db[DBTableNames.main_parameter]
    param_spec_coll = db[DBTableNames.main_param_spec]

    # 清理旧的PARAMETERS_SPEC记录
    param_spec_coll.delete_many({
        ModelCfgFields.configname: cfg_name,
        ModelCfgFields.taskname: task_name
    })

    # 插入新记录（与run_seims.py行为一致，不检查参数名是否存在）
    inserted = 0
    for item in cali_items[1:]:  # 跳过标题行
        if len(item) < 3:
            continue
        name = item[0].strip().upper()
        value = float(item[1].strip())
        change = item[2].strip().upper()

        # SEIMS使用IMPACT字段存储校准值（对于VC模式，GetAdjustedValue使用Impact）
        param_spec_coll.insert_one({
            ModelParamFields.name: name,
            ModelParamFields.impact: value,
            ModelParamFields.change: change,
            ModelCfgFields.configname: cfg_name,
            ModelCfgFields.taskname: task_name
        })
        inserted += 1

    client.close()
    print(f"Imported {inserted} parameters to PARAMETERS_SPEC (task={task_name})")
    return inserted


if __name__ == '__main__':
    if len(sys.argv) < 4:
        print("Usage: python import_param_spec.py <model_dir> <cfg_name> <task_name>")
        sys.exit(1)
    import_param_spec(sys.argv[1], sys.argv[2], sys.argv[3])
