"""Validated environment configuration."""
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    database_path: str = os.getenv("DATABASE_PATH", "data/recovery.db")
    kube_context: str = os.getenv("KUBE_CONTEXT", "kind-proactive-recovery")
    allowed_contexts: tuple[str, ...] = tuple(x.strip() for x in os.getenv("ALLOWED_KUBE_CONTEXTS", "kind-proactive-recovery").split(",") if x.strip())
    namespace: str = os.getenv("NAMESPACE", "proactive-recovery-lab")
    prometheus_url: str = os.getenv("PROMETHEUS_URL", "http://localhost:9090")
    observe_only: bool = os.getenv("OBSERVE_ONLY", "true").lower() == "true"
    kill_switch: bool = os.getenv("GLOBAL_KILL_SWITCH", "true").lower() == "true"
    feedback_enabled: bool = os.getenv("FEEDBACK_ENABLED", "true").lower() == "true"
    epsilon: float = float(os.getenv("EPSILON", "0.1"))
    stability_window_seconds: int = int(os.getenv("STABILITY_WINDOW_SECONDS", "120"))
    allow_node_operations: bool = os.getenv("ALLOW_NODE_OPERATIONS", "false").lower() == "true"

settings = Settings()
if not 0 <= settings.epsilon <= 1:
    raise ValueError("EPSILON must be between 0 and 1")
