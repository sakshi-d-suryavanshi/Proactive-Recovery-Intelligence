"""Fail-closed safety guards; never defaults to live mutation."""
from datetime import datetime, timezone, timedelta
class SafetyError(RuntimeError): pass
def verify_context(current: str, allowed):
    if current not in allowed: raise SafetyError(f"Refusing operation: Kubernetes context {current!r} is not allowlisted {list(allowed)!r}")
def authorize_mutation(*, observe_only=True, kill_switch=True, confirmed=False):
    if kill_switch: raise SafetyError("Global kill switch is enabled")
    if observe_only: raise SafetyError("Observe-only mode is enabled")
    if not confirmed: raise SafetyError("Explicit operator confirmation is required")
def enforce_action_budget(timestamps, now=None, max_actions=3, window_seconds=1800):
    now=now or datetime.now(timezone.utc); cutoff=now-timedelta(seconds=window_seconds)
    recent=[t for t in timestamps if t >= cutoff]
    if len(recent)>=max_actions: raise SafetyError(f"Action budget exceeded: {len(recent)} actions in rolling window")
