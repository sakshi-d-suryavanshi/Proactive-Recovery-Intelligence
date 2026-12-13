"""Canonical JSON snapshots with integrity hashes."""
import json, hashlib
from datetime import datetime, timezone
def make_snapshot(target: str, payload: dict):
    canonical=json.dumps(payload,sort_keys=True,separators=(",",":"))
    return {"target":target,"payload":payload,"sha256":hashlib.sha256(canonical.encode()).hexdigest(),"created_at":datetime.now(timezone.utc).isoformat(),"valid":True}
def verify_snapshot(snapshot):
    canonical=json.dumps(snapshot["payload"],sort_keys=True,separators=(",",":"))
    return snapshot.get("valid") is True and hashlib.sha256(canonical.encode()).hexdigest()==snapshot.get("sha256")
