import os, subprocess, multiprocessing
from pymongo import MongoClient

MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
SEIMS_BIN = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
DB_NAME = "demo_AndrewsForest30m_model"

base_params = {
    "ANISOTROPY": 30.0,
    "CH_N": 0.18,
    "CONDUCTIVITY": 50.0,
    "FAST_RATIO": 0.90,
    "FC_ADJUST": 1.0,
    "GW0": 0.5,
    "KG": 0.1,
    "KI": 0.007,
    "K_BLOW": 1.0,
    "LAG_SNOW": 0.3,
    "MACROPORE_FACTOR": 21.0,
    "MANNING": 0.03,
    "MOIST_IN": 0.58,
    "OL_SPEED_FACTOR": 0.5,
    "SNO50COV": 0.5,
    "SNOCOVMX": 20.0,
    "T0": 0.5,
    "T_SNOW": 0.0,
}

ki_vals = [0.005, 0.007, 0.01, 0.015, 0.02]
manning_vals = [0.02, 0.03, 0.05, 0.08]

def run_combo(args):
    ki, manning = args
    task_name = f"KI{ki:.3f}_MN{manning:.2f}"
    
    client = MongoClient("127.0.0.1", 27017)
    db = client[DB_NAME]
    db["PARAMETERS_SPEC"].delete_many({"TASK": task_name})
    
    params = dict(base_params)
    params["KI"] = ki
    params["MANNING"] = manning
    
    docs = []
    for name, impact in params.items():
        docs.append({
            "NAME": name,
            "IMPACT": impact,
            "CHANGE": "VC",
            "SUB_MODEL": "storm",
            "TASK": task_name,
            "VALUE": impact,
        })
    if docs:
        db["PARAMETERS_SPEC"].insert_many(docs)
    
    for doc in db["FILE_OUT_SPEC"].find({"TASK": "SingleRun"}):
        del doc["_id"]
        doc["TASK"] = task_name
        db["FILE_OUT_SPEC"].replace_one(
            {"TASK": task_name, "OUTPUTID": doc["OUTPUTID"]},
            doc,
            upsert=True
        )
    
    client.close()
    
    cmd = [
        SEIMS_BIN,
        "-wp", MODEL_DIR,
        "-cfg", "storm",
        "-mode", "1",
        "-fdir", "0",
        "-lyr", "1",
        "-thread", "1",
        "-task", task_name,
    ]
    logfile = f"/workspace/SEIMS/scan_kimn_{task_name}.log"
    with open(logfile, "w") as f:
        subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    return task_name

if __name__ == "__main__":
    combos = [(k, m) for k in ki_vals for m in manning_vals]
    print(f"Scanning {len(combos)} combinations...")
    with multiprocessing.Pool(16) as pool:
        results = pool.map(run_combo, combos)
    print("Done:", results)
