"""Five-minute rolling telemetry feature extraction."""
import numpy as np
def summarize_signal(points):
    """points is ordered [(unix_seconds, value), ...]; missing values are ignored."""
    clean=[(float(t),float(v)) for t,v in points if v is not None and np.isfinite(float(v))]
    if not clean: return {"mean":None,"maximum":None,"last":None,"slope":None}
    x=np.array([p[0] for p in clean]); y=np.array([p[1] for p in clean])
    slope=float(np.polyfit(x-x[0],y,1)[0]) if len(clean)>=2 and np.ptp(x)>0 else 0.0
    return {"mean":float(np.mean(y)),"maximum":float(np.max(y)),"last":float(y[-1]),"slope":slope}
def feature_vector(signal_windows):
    result={}
    for name,points in signal_windows.items():
        for key,value in summarize_signal(points).items(): result[f"{name}_{key}"]=value
    return result
