"""Read-only Prometheus telemetry and historical research features."""
from datetime import datetime, timezone
from typing import Any

import requests

from backend.predictor.features import feature_vector


class PrometheusClient:
    """Query live and historical metrics from the Prometheus HTTP API."""

    def __init__(self, base_url: str, timeout: float = 8.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def query(self, promql: str) -> list[dict[str, Any]]:
        response = requests.get(
            f"{self.base_url}/api/v1/query",
            params={"query": promql},
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()

        if payload.get("status") != "success":
            raise RuntimeError(f"Prometheus query failed: {payload}")

        return payload["data"]["result"]

    def query_range(self, promql: str, start: float, end: float,
                    step: int = 15) -> list[dict[str, Any]]:
        """Return timestamped samples from Prometheus."""
        if start >= end:
            raise ValueError("Range start must be earlier than end")
        if step < 1:
            raise ValueError("Step must be positive")

        response = requests.get(
            f"{self.base_url}/api/v1/query_range",
            params={
                "query": promql,
                "start": start,
                "end": end,
                "step": step,
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()

        if payload.get("status") != "success":
            raise RuntimeError(f"Prometheus range query failed: {payload}")

        return payload["data"]["result"]

    @staticmethod
    def number(result):
        if not result:
            return 0.0
        return float(result[0]["value"][1])

    @staticmethod
    def latest_value(result):
        if not result:
            return None
        return float(result[0]["value"][1])

    @staticmethod
    def series(result):
        rows = []
        for item in result:
            sample = item["value"]
            labels = item.get("metric", {})
            rows.append({
                "instance": labels.get("instance", "unknown"),
                "node": labels.get(
                    "node", labels.get("instance", "unknown")
                ),
                "value": float(sample[1]),
            })
        return rows

    @staticmethod
    def range_points(result):
        """Average available series at each timestamp."""
        grouped = {}

        for item in result:
            for timestamp, raw_value in item.get("values", []):
                try:
                    value = float(raw_value)
                    if value == value and abs(value) != float("inf"):
                        grouped.setdefault(float(timestamp), []).append(value)
                except (TypeError, ValueError):
                    continue

        return [
            (timestamp, sum(values) / len(values))
            for timestamp, values in sorted(grouped.items())
        ]

    def research_features(self, namespace: str, start: float,
                          end: float, step: int = 15):
        """Build features from actual historical Prometheus samples."""
        safe_namespace = (
            namespace.replace("\\", "\\\\").replace('"', '\\"')
        )

        queries = {
            "cpu_percent": (
                '100 * (1 - avg(rate('
                'node_cpu_seconds_total{mode="idle"}[1m])))'
            ),
            "memory_percent": (
                '100 * avg(1 - (node_memory_MemAvailable_bytes '
                '/ node_memory_MemTotal_bytes))'
            ),
            "running_pods": (
                'sum(kube_pod_status_phase'
                f'{{namespace="{safe_namespace}",phase="Running"}} == 1)'
            ),
            "storefront_available": (
                'probe_success{job="online-boutique-storefront"}'
            ),
            "storefront_response_ms": (
                '1000 * probe_duration_seconds'
                '{job="online-boutique-storefront"}'
            ),
        }

        windows = {}
        sample_counts = {}

        for name, promql in queries.items():
            result = self.query_range(promql, start, end, step)
            points = self.range_points(result)
            windows[name] = points
            sample_counts[name] = len(points)

        return {
            "source": "prometheus",
            "namespace": namespace,
            "window_start": datetime.fromtimestamp(
                start, timezone.utc
            ).isoformat(),
            "window_end": datetime.fromtimestamp(
                end, timezone.utc
            ).isoformat(),
            "step_seconds": step,
            "sample_counts": sample_counts,
            "features": feature_vector(windows),
        }

    def research_timeseries(self, namespace: str, start: float,
                            end: float, step: int = 15):
        """Return timestamped historical telemetry for dashboard charts."""
        safe_namespace = (
            namespace.replace("\\\\", "\\\\\\\\").replace('"', '\\"')
        )

        queries = {
            "cpu_percent": (
                '100 * (1 - avg(rate('
                'node_cpu_seconds_total{mode="idle"}[1m])))'
            ),
            "memory_percent": (
                '100 * avg(1 - (node_memory_MemAvailable_bytes '
                '/ node_memory_MemTotal_bytes))'
            ),
            "running_pods": (
                'sum(kube_pod_status_phase'
                f'{{namespace="{safe_namespace}",phase="Running"}} == 1)'
            ),
            "storefront_available": (
                'probe_success{job="online-boutique-storefront"}'
            ),
            "storefront_response_ms": (
                '1000 * probe_duration_seconds'
                '{job="online-boutique-storefront"}'
            ),
        }

        timeseries = {}
        sample_counts = {}

        for name, promql in queries.items():
            result = self.query_range(promql, start, end, step)
            points = self.range_points(result)
            timeseries[name] = [
                {
                    "timestamp": datetime.fromtimestamp(
                        timestamp, timezone.utc
                    ).isoformat(),
                    "value": value,
                }
                for timestamp, value in points
            ]
            sample_counts[name] = len(points)

        return {
            "source": "prometheus",
            "namespace": namespace,
            "window_start": datetime.fromtimestamp(
                start, timezone.utc
            ).isoformat(),
            "window_end": datetime.fromtimestamp(
                end, timezone.utc
            ).isoformat(),
            "step_seconds": step,
            "sample_counts": sample_counts,
            "timeseries": timeseries,
        }

    def research_snapshot(self, namespace: str):
        safe_namespace = (
            namespace.replace("\\", "\\\\").replace('"', '\\"')
        )

        cpu = self.query(
            '100 * (1 - avg by (instance) '
            '(rate(node_cpu_seconds_total{mode="idle"}[1m])))'
        )
        memory = self.query(
            "100 * (1 - (node_memory_MemAvailable_bytes "
            "/ node_memory_MemTotal_bytes))"
        )
        total_pods = self.query(
            f'count(kube_pod_info{{namespace="{safe_namespace}"}})'
        )
        running_pods = self.query(
            'count(kube_pod_status_phase'
            f'{{namespace="{safe_namespace}",phase="Running"}} == 1)'
        )
        total_targets = self.query("count(up)")
        healthy_targets = self.query("sum(up)")

        storefront_success = self.query(
            'probe_success{job="online-boutique-storefront"}'
        )
        storefront_status = self.query(
            'probe_http_status_code{job="online-boutique-storefront"}'
        )
        storefront_duration = self.query(
            'probe_duration_seconds{job="online-boutique-storefront"}'
        )

        success_value = self.latest_value(storefront_success)
        status_value = self.latest_value(storefront_status)
        duration_value = self.latest_value(storefront_duration)

        if success_value is None:
            storefront_monitoring_status = "no_data"
            storefront_available = None
        elif success_value >= 1:
            storefront_monitoring_status = "healthy"
            storefront_available = True
        else:
            storefront_monitoring_status = "unavailable"
            storefront_available = False

        total = int(self.number(total_pods))
        running = int(self.number(running_pods))
        targets = int(self.number(total_targets))
        healthy = int(self.number(healthy_targets))

        return {
            "source": "prometheus",
            "collected_at": datetime.now(timezone.utc).isoformat(),
            "namespace": namespace,
            "cpu_percent": self.series(cpu),
            "memory_percent": self.series(memory),
            "pods": {
                "total": total,
                "running": running,
                "not_running": max(total - running, 0),
            },
            "targets": {
                "total": targets,
                "up": healthy,
                "down": max(targets - healthy, 0),
            },
            "storefront": {
                "available": storefront_available,
                "http_status_code": (
                    int(status_value) if status_value is not None else None
                ),
                "response_time_seconds": duration_value,
                "monitoring_status": storefront_monitoring_status,
            },
        }
