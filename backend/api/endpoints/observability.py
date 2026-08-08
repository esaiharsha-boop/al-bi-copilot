from fastapi import APIRouter
import json
import os

router = APIRouter()

@router.get("/logs")
def get_audit_logs():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    log_file = os.path.join(base_dir, "logs", "audit_telemetry.jsonl")
    
    if not os.path.exists(log_file):
        return {"logs": []}

    logs = []
    with open(log_file, "r") as f:
        for line in f:
            if line.strip():
                logs.append(json.loads(line))

    # Return recent logs descending
    return {"logs": list(reversed(logs))[:50]}
