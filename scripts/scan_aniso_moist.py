import os
import subprocess
import multiprocessing
from pymongo import MongoClient

MODEL_DIR = "/workspace/SEIMS/data/Andrews_Forest/demo_AndrewsForest30m_model"
SEIMS_BIN = "/workspace/SEIMS/build/seims/bin/seims_project/seims_omp"
DB_NAME = "demo_AndrewsForest30m_model"

base_params = {
    "ANISOTROPY": 15.0,
    "CH_N": 0.18,
    "CONDUCTIVITY": 66.0,
    "FAST_RATIO": 0.89,
    "FC_ADJUST": 1.0,
    "GW0": 0.5,
    "KG": 0.1,
    "KI": 0.007,
    "K_BLOW": 1.0,
    "LAG_SNOW": 0.3,
    "MACROPORE_FACTOR": 21.0,
    "MANNING": 0.03,
    "MOIST_IN": 0.61,
    "OL_SPEED_FACTOR": 0.5,
    "SNO50COV": 0.5,
    "SNOCOVMX": 20.0,
    "T0": 0.5,
    "T_SNOW": 0.0,
}

aniso_vals = [15, 20, 25, 30]
moist_vals = [0.58, 0.60, 0.62]
cond_vals = [50, 80, 100]
fr_vals = [0.90, 0.93]

def run_combo(args):
    aniso, moist, cond, fr = args
    task_name = f"A{aniso}_M{moist:.2f}_C{cond}_F{fr:.2f}"
    
    client = MongoClient("127.0.0.1", 27017)
    db = client[DB_NAME]
    db["PARAMETERS_SPEC"].delete_many({"TASK": task_name})
    
    params = dict(base_params)
    params["ANISOTROPY"] = aniso
    params["MOIST_IN"] = moist
    params["CONDUCTIVITY"] = cond
    params["FAST_RATIO"] = fr
    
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
    logfile = f"/workspace/SEIMS/scan_amcf_{task_name}.log"
    with open(logfile, "w") as f:
        subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    return task_name

if __name__ == "__main__":
    combos = [(a, m, c, f) for a in aniso_vals for m in moist_vals for c in cond_vals for f in fr_vals]
    print(f"Scanning {len(combos)} combinations...")
    with multiprocessing.Pool(16) as pool:
        results = pool.map(run_combo, combos)
    print("Done:", results)
