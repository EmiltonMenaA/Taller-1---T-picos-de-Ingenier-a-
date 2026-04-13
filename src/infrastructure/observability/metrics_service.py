"""Métricas expuestas en formato compatible con Prometheus."""

from __future__ import annotations

from collections import defaultdict
from time import perf_counter


class MetricsCollector:
    """Recolector simple de métricas HTTP."""

    def __init__(self) -> None:
        self.request_count: dict[tuple[str, str, int], int] = defaultdict(int)
        self.total_duration: dict[tuple[str, str], float] = defaultdict(float)

    def observe(self, method: str, path: str, status_code: int, duration_seconds: float) -> None:
        """Registra una petición HTTP."""
        self.request_count[(method, path, status_code)] += 1
        self.total_duration[(method, path)] += duration_seconds

    def render(self) -> str:
        """Devuelve el texto de exposición estilo Prometheus."""
        lines = [
            '# HELP http_requests_total Total HTTP requests.',
            '# TYPE http_requests_total counter',
        ]
        for (method, path, status_code), count in sorted(self.request_count.items()):
            lines.append(f'http_requests_total{{method="{method}",path="{path}",status="{status_code}"}} {count}')
        lines.extend([
            '# HELP http_request_duration_seconds_total Total duration of HTTP requests.',
            '# TYPE http_request_duration_seconds_total counter',
        ])
        for (method, path), duration in sorted(self.total_duration.items()):
            lines.append(f'http_request_duration_seconds_total{{method="{method}",path="{path}"}} {duration:.6f}')
        return "\n".join(lines) + "\n"


class MetricsTimer:
    """Ayudante de temporización para middleware."""

    def __init__(self) -> None:
        self.started_at = perf_counter()

    def elapsed(self) -> float:
        return perf_counter() - self.started_at
