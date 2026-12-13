"""Conservative no-action counterfactual estimators."""
def estimate_scale_out(cpu_cores, original_replicas: int, cpu_limit: float):
    if not cpu_cores or original_replicas <= 0 or cpu_limit <= 0: return {"status":"unknown","method":"scale_out_v1","reason":"missing CPU/replica/limit data"}
    rho=sum(cpu_cores)/(original_replicas*cpu_limit)
    return {"status":"estimated","method":"scale_out_v1","rho":rho,"violation_likely":rho>0.9,"confidence":"heuristic","limitations":"Assumes observed aggregate CPU would have remained on original replicas."}
def estimate_memory(old_bytes, current_bytes, slope_bytes_per_second, horizon_seconds):
    if old_bytes is None or current_bytes is None or slope_bytes_per_second in (None,0): return {"status":"unknown","method":"memory_v1","reason":"insufficient memory trend"}
    t_hat=(old_bytes-current_bytes)/slope_bytes_per_second
    if t_hat < 0: return {"status":"unknown","method":"memory_v1","reason":"trend direction inconsistent with depletion estimate"}
    return {"status":"estimated","method":"memory_v1","t_hat_seconds":t_hat,"violation_likely":t_hat<=horizon_seconds,"confidence":"heuristic","limitations":"Linear trend extrapolation; use paired-run calibration."}
def estimate_other(action_type, **_):
    return {"status":"unknown","method":f"{action_type}_paired_calibration_v1","reason":"No defensible online counterfactual; calibrate with paired observe-only/acting runs."}
