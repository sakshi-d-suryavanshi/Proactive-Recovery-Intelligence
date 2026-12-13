"""Deterministic episode manifest runner (safe metadata mode; fault execution is separate)."""
import argparse, json, random, uuid
from pathlib import Path
from datetime import datetime, timezone
from backend.storage.db import Database, utcnow
from backend.recovery.safety import verify_context
SCENARIOS={"F1","F2","F3","F4","F5","C1","C2"}; WORKLOADS={"steady","ramp","spike","wave"}
def create_episode(db,scenario,workload,seed,mode="observe",pair_id=None):
    if scenario not in SCENARIOS or workload not in WORKLOADS: raise ValueError("Unsupported scenario/workload")
    random.seed(seed); eid=str(uuid.uuid4()); manifest={"episode_id":eid,"scenario":scenario,"workload":workload,"seed":seed,"mode":mode,"created_at":utcnow(),"random_seed":seed,"execution":"manifest_only"}
    with db.transaction() as c: c.execute("INSERT INTO episodes(id,pair_id,scenario,workload,seed,mode,status,manifest_json,created_at) VALUES(?,?,?,?,?,?,?,?,?)",(eid,pair_id,scenario,workload,seed,mode,"planned",json.dumps(manifest),utcnow()))
    return manifest
def main():
    p=argparse.ArgumentParser(); p.add_argument("--scenario",default="F1",choices=sorted(SCENARIOS)); p.add_argument("--workload",default="steady",choices=sorted(WORKLOADS)); p.add_argument("--seed",type=int,default=42); p.add_argument("--database",default="data/recovery.db"); a=p.parse_args(); m=create_episode(Database(a.database),a.scenario,a.workload,a.seed); print(json.dumps(m,indent=2))
if __name__=="__main__": main()
