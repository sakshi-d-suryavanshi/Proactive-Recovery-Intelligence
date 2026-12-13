"""Non-blocking verification scheduler primitives."""
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
@dataclass
class PendingVerification:
    action_id: str
    target: str
    started_at: datetime
    due_at: datetime
    samples: list[dict] = field(default_factory=list)
    status: str = "pending"
def schedule_verification(action_id,target,window_seconds=120,now=None):
    now=now or datetime.now(timezone.utc)
    return PendingVerification(action_id,target,now,now+timedelta(seconds=window_seconds))
def due_verifications(items,now=None):
    now=now or datetime.now(timezone.utc)
    return [item for item in items if item.status=="pending" and item.due_at<=now]
