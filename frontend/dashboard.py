"""Aesthetic Streamlit SRE console; all operational controls remain fail-closed."""
import streamlit as st
import pandas as pd
import requests
import time
from pathlib import Path
from backend.config import settings

st.set_page_config(page_title="Aegis | Recovery Verification",page_icon="◈",layout="wide",initial_sidebar_state="expanded")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
html,body,[class*='css']{font-family:'Manrope',sans-serif;background:#080d18;color:#e7edf7}
.stApp{background:radial-gradient(ellipse at 15% 0%,#14243c 0%,#080d18 48%)}
[data-testid='stSidebar']{background:#0c1423;border-right:1px solid #1c2b43}
[data-testid='stMetric']{background:linear-gradient(145deg,#121f33,#0d1727);border:1px solid #233650;padding:18px;border-radius:14px}
[data-testid='stMetricValue']{color:#f2f6ff;font-family:'DM Mono',monospace}
.hero{padding:26px 30px;border:1px solid #263c59;border-radius:18px;background:linear-gradient(115deg,rgba(23,48,77,.9),rgba(13,24,41,.8));margin-bottom:22px}
.eyebrow{color:#63d9c4;letter-spacing:2px;font:500 11px 'DM Mono'}
.hero h1{font-size:32px;letter-spacing:-1.3px;margin:8px 0}.muted{color:#91a4bd}.pill{display:inline-block;border:1px solid #36506d;border-radius:20px;padding:5px 10px;color:#a9c4e6;font:11px 'DM Mono'}
.section{font-size:17px;font-weight:800;margin:22px 0 12px}.stButton>button{border-radius:9px;border:1px solid #31506e;background:#142840;color:#e8f5ff}
</style>""",unsafe_allow_html=True)
with st.sidebar:
 st.markdown("### ◈ AEGIS / OPS")
 page=st.radio("NAVIGATION",["Overview","Telemetry","Recovery & Verification","Learning","Experiments","Evaluation","Safety & Settings"],label_visibility="collapsed")
 st.divider(); st.caption("RESEARCH BUILD · v0.1.0"); st.caption("Kubernetes · kind · Online Boutique")
st.markdown("<div class='hero'><div class='eyebrow'>PROACTIVE RECOVERY INTELLIGENCE / CONTROL ROOM</div><h1>Recovery, <span style='color:#63d9c4'>verified.</span></h1><div class='muted'>Evidence-led self-healing for Kubernetes. Observe the signal, understand the action, verify the outcome.</div><br><span class='pill'>● OBSERVE-ONLY DEFAULT</span> &nbsp; <span class='pill'>◈ COUNTERFACTUAL VERIFICATION</span></div>",unsafe_allow_html=True)
api=st.sidebar.text_input("Flask API", "http://127.0.0.1:5000")
try:
 status=requests.get(api+"/api/status",timeout=1).json(); api_ok=True
except Exception: status={"controller":"offline","observe_only":True,"kill_switch":True,"context":settings.kube_context}; api_ok=False
if page=="Overview":
 st.markdown("<div class='section'>SYSTEM SNAPSHOT</div>",unsafe_allow_html=True)
 c=st.columns(4); c[0].metric("API LINK","ONLINE" if api_ok else "OFFLINE"); c[1].metric("CONTROL MODE","OBSERVE ONLY"); c[2].metric("KILL SWITCH","ENGAGED" if status.get('kill_switch',True) else "DISENGAGED"); c[3].metric("K8S CONTEXT",status.get("context","unknown"))

 st.markdown("<div class='section'>LIVE FAILURE PREDICTION</div>",unsafe_allow_html=True)
 try:
  prediction_response=requests.get(
   api+"/api/research/predict",
   params={"window_seconds":300,"step_seconds":15},
   timeout=15
  )
  prediction_response.raise_for_status()
  prediction_data=prediction_response.json()
  prediction=prediction_data.get("prediction",{})
  features=prediction_data.get("features",{})

  prediction_status=prediction.get("status","insufficient_data")

  if prediction_status=="healthy":
   st.success("System assessment: HEALTHY — no provisional warning rules triggered.")
  elif prediction_status=="warning":
   st.warning("System assessment: WARNING — one or more provisional warning rules triggered.")
  else:
   st.info("System assessment: INSUFFICIENT DATA — a reliable assessment is not available.")

  metric_columns=st.columns(4)
  cpu=features.get("cpu_percent_last")
  memory=features.get("memory_percent_last")
  pods=features.get("running_pods_last")
  probe=features.get("storefront_response_ms_last")

  metric_columns[0].metric("CPU usage",f"{cpu:.2f}%" if cpu is not None else "NO DATA")
  metric_columns[1].metric("Memory usage",f"{memory:.2f}%" if memory is not None else "NO DATA")
  metric_columns[2].metric("Running pods",f"{pods:.0f}" if pods is not None else "NO DATA")
  metric_columns[3].metric("Storefront probe",f"{probe:.2f} ms" if probe is not None else "NO DATA")

  warnings=prediction.get("warnings",[])
  if warnings:
   st.markdown("#### Triggered warning rules")
   for warning in warnings:
    st.warning(
     f"{warning['failure_type']}: {warning['reason']} "
     f"Observed {warning['observed_value']} {warning['unit']} "
     f"(threshold {warning['operator']} {warning['threshold']} {warning['unit']})."
    )
  elif prediction_status=="healthy":
   st.caption("No warning rules were triggered by the available telemetry.")

  if prediction.get("missing_signals"):
   st.caption("Missing signals: "+", ".join(prediction["missing_signals"]))

  st.caption(
   "Prediction method: rule-based baseline · "
   "Calibrated failure probability: unavailable · "
   "Recovery executed: No."
  )
  st.caption(
   "Storefront response time is a synthetic HTTP probe, not customer request p95 latency. "
   "Warning thresholds are provisional and not yet research-calibrated."
  )

 except Exception as exc:
  st.error("Live prediction is unavailable.")
  st.caption(str(exc))
  st.info("Check that Flask is running on port 5000 and Prometheus is available.")
 st.markdown("<div class='section'>THE VERIFICATION LOOP</div>",unsafe_allow_html=True)
 cols=st.columns(4)
 for col,(n,t,d) in zip(cols,[("01","TELEMETRY","Prometheus · 15s sampling"),("02","PREDICTOR","Failure type · probability"),("03","ACTION","Policy · snapshot · guard"),("04","VERIFIER","SLO · counterfactual · verdict")]):
  with col: st.markdown(f"<div style='padding:18px;border:1px solid #263c59;border-radius:13px;background:#101b2b'><div class='eyebrow'>{n}</div><h3>{t}</h3><div class='muted'>{d}</div></div>",unsafe_allow_html=True)
 st.info("No live Kubernetes mutation is enabled. Connect and validate the local cluster before controlled experiments.")

elif page=="Telemetry":
    st.subheader("Live Kubernetes telemetry")
    st.caption("Real measurements from Prometheus · 15-second scrape configuration")

    if st.button("Refresh live telemetry", type="primary"):
        st.session_state.pop("telemetry_snapshot", None)
        st.session_state.pop("telemetry_error", None)

    if "telemetry_snapshot" not in st.session_state and "telemetry_error" not in st.session_state:
        try:
            response = requests.get(api + "/api/telemetry", timeout=12)
            response.raise_for_status()
            snapshot = response.json()

            if snapshot.get("source") != "prometheus":
                raise RuntimeError("Unexpected telemetry source")

            st.session_state["telemetry_snapshot"] = snapshot

        except Exception as exc:
            st.session_state["telemetry_error"] = str(exc)

    if "telemetry_error" in st.session_state:
        st.error("Live telemetry unavailable")
        st.code(st.session_state["telemetry_error"])
        st.info("Check Flask on port 5000 and the Prometheus port-forward on port 9090.")

    elif "telemetry_snapshot" in st.session_state:
        data = st.session_state["telemetry_snapshot"]
        pods = data.get("pods", {})
        targets = data.get("targets", {})

        st.success("Connected to live Prometheus telemetry")

        st.caption(
            f"Namespace: {data.get('namespace')} · "
            f"Collected: {data.get('collected_at')}"
        )

        columns = st.columns(4)
        columns[0].metric(
            "Running pods",
            f"{pods.get('running', 0)}/{pods.get('total', 0)}"
        )
        columns[1].metric(
            "CPU average",
            f"{sum(x['value'] for x in data.get('cpu_percent', [])) / max(len(data.get('cpu_percent', [])), 1):.2f}%"
        )
        columns[2].metric(
            "Memory average",
            f"{sum(x['value'] for x in data.get('memory_percent', [])) / max(len(data.get('memory_percent', [])), 1):.2f}%"
        )
        columns[3].metric(
            "Monitoring targets",
            f"{targets.get('up', 0)}/{targets.get('total', 0)}"
        )

        st.markdown("### CPU utilization by node")
        cpu_rows = data.get("cpu_percent", [])
        if cpu_rows:
            cpu_df = pd.DataFrame([
                {"Node exporter": item["instance"],
                 "CPU utilization (%)": round(item["value"], 2)}
                for item in cpu_rows
            ]).set_index("Node exporter")
            st.bar_chart(cpu_df)
        else:
            st.warning("No CPU measurements were returned.")

        st.markdown("### Memory utilization by node")
        memory_rows = data.get("memory_percent", [])
        if memory_rows:
            memory_df = pd.DataFrame([
                {"Node exporter": item["instance"],
                 "Memory utilization (%)": round(item["value"], 2)}
                for item in memory_rows
            ]).set_index("Node exporter")
            st.bar_chart(memory_df)
        else:
            st.warning("No memory measurements were returned.")

        st.markdown("### Monitoring target health")
        target_columns = st.columns(3)
        target_columns[0].metric("Total targets", targets.get("total", 0))
        target_columns[1].metric("Targets UP", targets.get("up", 0))
        target_columns[2].metric("Targets DOWN", targets.get("down", 0))

        if targets.get("down", 0) > 0:
            st.warning(
                f"{targets['down']} monitoring targets are DOWN. "
                "Review Prometheus Status → Targets."
            )
        else:
            st.success("All Prometheus monitoring targets are UP.")

        if pods.get("not_running", 0) > 0:
            st.warning(f"{pods['not_running']} application pods are not in Running phase.")

        st.markdown("### Online Boutique storefront health")
        storefront = data.get("storefront", {})
        available = storefront.get("available")
        storefront_status = storefront.get("monitoring_status", "no_data")
        http_code = storefront.get("http_status_code")
        response_seconds = storefront.get("response_time_seconds")

        if storefront_status == "healthy":
            st.success("Online Boutique storefront is reachable.")
        elif storefront_status == "unavailable":
            st.error("Online Boutique storefront probe failed.")
        else:
            st.warning("No storefront probe measurements are available.")

        storefront_columns = st.columns(3)
        storefront_columns[0].metric(
            "Storefront availability",
            "AVAILABLE" if available is True else (
                "UNAVAILABLE" if available is False else "NO DATA"
            )
        )
        storefront_columns[1].metric(
            "HTTP status",
            str(http_code) if http_code is not None else "NO DATA"
        )
        storefront_columns[2].metric(
            "Synthetic response time",
            f"{response_seconds * 1000:.2f} ms"
            if response_seconds is not None else "NO DATA"
        )

        st.caption(
            "Source: Prometheus Blackbox Exporter. Response time is a "
            "synthetic HTTP probe measurement, not customer request p95 latency."
        )


        st.caption(
            "Source: Prometheus HTTP API. "
            "These are measured values, not simulated or fabricated results."
        )

        st.divider()
        st.subheader("Historical telemetry")
        st.caption(
            "Timestamped measurements retrieved directly from the "
            "Prometheus range-query API."
        )

        window_options = {
            "Last 5 minutes": 300,
            "Last 15 minutes": 900,
            "Last 30 minutes": 1800,
            "Last 60 minutes": 3600,
        }

        selected_window = st.selectbox(
            "Historical time window",
            list(window_options.keys()),
            key="historical_window",
        )

        if st.button("Refresh historical charts", type="primary"):
            st.session_state.pop("historical_timeseries", None)
            st.session_state.pop("historical_timeseries_error", None)

        if (
            "historical_timeseries" not in st.session_state
            and "historical_timeseries_error" not in st.session_state
        ):
            try:
                historical_response = requests.get(
                    api + "/api/research/timeseries",
                    params={
                        "window_seconds": window_options[selected_window],
                        "step_seconds": 15,
                    },
                    timeout=20,
                )
                historical_response.raise_for_status()
                historical_data = historical_response.json()

                if historical_data.get("source") != "prometheus":
                    raise RuntimeError("Unexpected historical data source")

                st.session_state["historical_timeseries"] = historical_data

            except Exception as exc:
                st.session_state["historical_timeseries_error"] = str(exc)

        if "historical_timeseries_error" in st.session_state:
            st.error("Historical telemetry is unavailable.")
            st.code(st.session_state["historical_timeseries_error"])
            st.info(
                "Check Flask on port 5000 and the Prometheus port-forward "
                "on port 9090, then refresh the historical charts."
            )

        elif "historical_timeseries" in st.session_state:
            historical = st.session_state["historical_timeseries"]
            series = historical.get("timeseries", {})
            counts = historical.get("sample_counts", {})

            st.caption(
                f"Window: {historical.get('window_start')} to "
                f"{historical.get('window_end')} · "
                f"Sampling interval: {historical.get('step_seconds')} seconds"
            )

            def show_historical_chart(signal, title, y_label):
                rows = series.get(signal, [])
                if not rows:
                    st.warning(f"No historical samples available for {title}.")
                    return

                frame = pd.DataFrame(rows)
                frame["timestamp"] = pd.to_datetime(frame["timestamp"])
                frame = frame.set_index("timestamp")
                frame = frame.rename(columns={"value": y_label})

                st.markdown(f"### {title}")
                st.caption(f"Samples: {counts.get(signal, len(rows))}")
                st.line_chart(frame[[y_label]], use_container_width=True)

            show_historical_chart(
                "cpu_percent", "Historical CPU utilization", "CPU (%)"
            )
            show_historical_chart(
                "memory_percent", "Historical memory utilization", "Memory (%)"
            )
            show_historical_chart(
                "running_pods", "Running application pods", "Running pods"
            )
            show_historical_chart(
                "storefront_available",
                "Storefront availability",
                "Availability (1 = available, 0 = unavailable)",
            )
            show_historical_chart(
                "storefront_response_ms",
                "Storefront synthetic probe response time",
                "Response time (ms)",
            )

            st.caption(
                "The storefront response time is a synthetic HTTP probe, "
                "not customer request p95 latency. Historical values are "
                "Prometheus measurements, not simulated data."
            )

    st.divider()
    st.subheader("Download observation dataset")
    st.caption("Exported Prometheus observation measurements in CSV format.")

    export_path = Path("exports/observation_telemetry.csv")
    if export_path.is_file():
        st.download_button(
            label="Download telemetry CSV",
            data=export_path.read_bytes(),
            file_name="observation_telemetry.csv",
            mime="text/csv",
            key="download_observation_telemetry",
        )
        st.caption(
            "This file contains the previously exported observation samples. "
            "Regenerate the CSV after collecting additional samples."
        )
    else:
        st.info("The observation CSV export has not been generated yet.")

elif page=="Recovery & Verification":
 st.subheader("Action ledger")
 st.caption("Recorded actions and their verification history. This page does not execute recovery or rollback.")
 try:
  rows=requests.get(api+"/api/actions",timeout=3).json()
  st.dataframe(pd.DataFrame(rows),use_container_width=True)
 except requests.RequestException as exc:
  st.warning(f"Could not retrieve action records: {exc}")

 st.divider()
 st.subheader("Recovery verification history")
 try:
  verification_response=requests.get(api+"/api/recovery/verifications",timeout=3)
  verification_response.raise_for_status()
  verification_data=verification_response.json()
  records=verification_data.get("verifications",[])
  st.metric("Recorded verdicts",verification_data.get("count",0))
  if records:
   st.dataframe(pd.DataFrame(records),use_container_width=True)
   for record in records:
    with st.expander(f"Action {record['action_id']} · {record['verdict'].upper()}"):
     st.write(record.get("explanation","No explanation recorded."))
     st.json(record.get("evidence",{}))
  else:
   st.info("No recovery-verification records exist yet. Observation-only sessions are not recovery actions and cannot produce recovery verdicts.")
 except requests.RequestException as exc:
  st.warning(f"Could not retrieve verification history: {exc}")

 st.subheader("Verifier decision model")
 st.write("Effective · Unnecessary · Ineffective · Harmful · Ambiguous.")
 st.caption("Verdicts are based on submitted evidence. Snapshot integrity is checked, but operator-supplied telemetry and counterfactual evidence are not independently validated. Ambiguous means insufficient evidence; it does not mean healthy.")
elif page=="Learning":
 failure=st.selectbox("Failure family",["cpu","memory","pod_instability","node","network"]); st.json(requests.get(api+f"/api/bandit/{failure}",timeout=2).json() if api_ok else {})
 st.caption("Feedback switch is configured in .env; Q values persist in SQLite.")
elif page=="Experiments":
 st.subheader("Episode configuration"); scenario=st.selectbox("Scenario",["F1","F2","F3","F4","F5","C1","C2"]); workload=st.selectbox("Workload shape",["steady","ramp","spike","wave"]); seed=st.number_input("Deterministic seed",min_value=0,value=42,step=1)
 if st.button("Validate dry-run configuration"):
  r=requests.post(api+"/api/experiments/validate",json={"scenario":scenario,"workload":workload,"seed":int(seed)},timeout=3); st.json(r.json())
 st.warning("Validation only: this interface does not launch destructive faults. Use documented runner and preflight steps.")

 st.divider()
 st.subheader("Observe-only research session")
 st.caption(
  "Starts a telemetry observation session. No fault injection, "
  "Kubernetes changes, or recovery actions are performed."
 )

 if st.button("Start observation-only session", key="start_observation_session"):
  try:
   response = requests.post(
    api + "/api/research/observation-sessions",
    timeout=5
   )
   if response.status_code == 201:
    st.session_state["observation_session"] = response.json()
   else:
    st.error("Could not start observation session.")
    st.json(response.json())
  except requests.RequestException as exc:
   st.error(f"Observation API request failed: {exc}")

 active_session = st.session_state.get("observation_session")
 if active_session:
  st.success("Observation session created.")
  st.write("Session ID:", active_session["episode_id"])
  st.write("Status:", active_session["status"])
  st.caption("Fault injection: disabled · Recovery execution: disabled")

  if st.button(
   "Collect Prometheus observation sample",
   key="collect_observation_sample"
  ):
   try:
    sample_response = requests.post(
     api + f"/api/research/observation-sessions/{active_session['episode_id']}/samples",
     timeout=10
    )

    if sample_response.status_code == 201:
     sample = sample_response.json()
     st.success("Prometheus observation sample recorded.")
     st.write("Sample ID:", sample["sample_id"])
     st.write("Collected at:", sample["collected_at"])
     st.caption(
      "Predictions: not created · Outcomes: not created · "
      "Recovery: not executed"
     )
    else:
     st.error("Could not collect observation sample.")
     st.json(sample_response.json())

   except requests.RequestException as exc:
    st.error(f"Sample collection request failed: {exc}")

  st.divider()
  st.markdown("#### Bounded batch collection")
  st.caption(
   "Collects a limited number of Prometheus samples for this session. "
   "The batch stops if a collection request fails."
  )

  batch_count = st.number_input(
   "Number of samples",
   min_value=1,
   max_value=20,
   value=5,
   step=1,
   key="observation_batch_count"
  )
  batch_interval = st.number_input(
   "Interval between samples (seconds)",
   min_value=5,
   max_value=300,
   value=15,
   step=5,
   key="observation_batch_interval"
  )

  if st.button(
   "Start bounded sample collection",
   key="start_observation_batch"
  ):
   progress = st.progress(0)
   status_text = st.empty()
   collected = 0

   for index in range(int(batch_count)):
    if index > 0:
     time.sleep(int(batch_interval))

    try:
     batch_response = requests.post(
      api + f"/api/research/observation-sessions/{active_session['episode_id']}/samples",
      timeout=15
     )

     if batch_response.status_code != 201:
      status_text.error("Batch stopped because sample collection failed.")
      st.json(batch_response.json())
      break

     sample = batch_response.json()
     collected += 1
     progress.progress(collected / int(batch_count))
     status_text.write(
      f"Recorded sample {collected} of {int(batch_count)} "
      f"(Sample ID: {sample['sample_id']})"
     )

    except requests.RequestException as exc:
     status_text.error(f"Batch stopped after a request error: {exc}")
     break

   st.success(f"Batch finished. Successfully recorded {collected} sample(s).")
   st.caption(
    "No predictions, outcomes, fault injection, or recovery actions "
    "were created or executed."
   )


elif page=="Evaluation":
 st.subheader("Research evaluation")

 st.markdown("### Database evaluation")
 st.caption("Metrics are calculated from independently recorded and matched prediction/outcome pairs.")

 try:
  evaluation_response = requests.get(api+"/api/research/evaluation", timeout=3)
  evaluation_response.raise_for_status()
  evaluation = evaluation_response.json()

  if evaluation.get("status") == "ok":
   st.success("Evaluation data available")
  elif evaluation.get("status") == "insufficient_data":
   st.info("Insufficient labelled data. Record independently verified prediction and outcome pairs before interpreting evaluation metrics.")
  else:
   st.warning("The evaluation API did not return a completed evaluation.")

  counts = evaluation.get("confusion_matrix", {})
  st.markdown("#### Confusion matrix")
  cols = st.columns(4)
  for col, key, label in zip(
   cols, ["tp", "fp", "fn", "tn"],
   ["True positives", "False positives", "False negatives", "True negatives"]
  ):
   col.metric(label, counts.get(key, 0))

  metrics = evaluation.get("metrics", {})
  st.markdown("#### Classification metrics")

  def display_metric(value, percentage=False):
   if value is None:
    return "N/A"
   if percentage:
    return f"{value * 100:.2f}%"
   return f"{value:.3f}"

  cols = st.columns(3)
  cols[0].metric("Precision", display_metric(metrics.get("precision"), True))
  cols[1].metric("Recall", display_metric(metrics.get("recall"), True))
  cols[2].metric("False positive rate", display_metric(metrics.get("false_positive_rate"), True))

  cols = st.columns(3)
  cols[0].metric("Mean detection delay", display_metric(metrics.get("mean_detection_delay_seconds")))
  cols[1].metric("Median detection delay", display_metric(metrics.get("median_detection_delay_seconds")))
  cols[2].metric("Matched pairs", evaluation.get("matched_pairs", 0))

  st.caption(
   f"Unmatched predictions: {evaluation.get('unmatched_predictions', 0)} · "
   f"Unmatched outcomes: {evaluation.get('unmatched_outcomes', 0)}"
  )

  with st.expander("Evaluation method and limitations"):
   st.write("Method:", evaluation.get("method", "Not available"))
   for note in evaluation.get("notes", []):
    st.write("•", note)

 except requests.RequestException as exc:
  st.error(f"Could not retrieve database evaluation: {exc}")
 except (ValueError, TypeError, KeyError) as exc:
  st.error(f"Could not display evaluation results: {exc}")

 st.divider()
 st.markdown("### Measured experiment CSV results")
 p=Path("results/actual")
 csvs=list(p.glob("*.csv")) if p.exists() else []
 if csvs:
  selected=st.selectbox("Result file",csvs)
  st.dataframe(pd.read_csv(selected),use_container_width=True)
 else:
  st.info("No measured experiment CSV results yet. The repository intentionally contains no fabricated measurements.")

else:
 st.subheader("Safety center"); st.metric("Observe-only",str(status.get("observe_only",True))); st.metric("Global kill switch",str(status.get("kill_switch",True))); st.write("Expected context:",settings.kube_context); st.write("Allowed contexts:",settings.allowed_contexts); st.write("Node operations enabled:",settings.allow_node_operations)
 st.error("Node drain/cordon and live mutation are disabled by default. Do not use this system on production clusters.")
