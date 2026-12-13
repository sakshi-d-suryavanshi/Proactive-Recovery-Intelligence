"""Paired-run analysis helpers. Only analyze measured CSV inputs."""
import pandas as pd
from scipy.stats import wilcoxon
def paired_wilcoxon(frame, value, pair_col="pair_id", left="observe", right="acting"):
    pivot=frame.pivot(index=pair_col,columns="mode",values=value).dropna()
    if left not in pivot or right not in pivot: raise ValueError("Both paired modes are required")
    if len(pivot)<2: raise ValueError("At least two complete pairs are required")
    diff=pivot[left]-pivot[right]
    if (diff==0).all(): return {"n":len(diff),"statistic":0.0,"pvalue":1.0,"note":"All paired differences are zero; no evidence of a difference."}
    result=wilcoxon(pivot[left],pivot[right],zero_method="wilcox",alternative="two-sided",method="auto")
    return {"n":len(diff),"statistic":float(result.statistic),"pvalue":float(result.pvalue)}
def export_summary(input_csv,output_csv):
    df=pd.read_csv(input_csv); df.groupby(["scenario","workload","mode"],dropna=False).agg(episodes=("episode_id","nunique"),mean_slo_violation_minutes=("slo_violation_minutes","mean")).reset_index().to_csv(output_csv,index=False)
