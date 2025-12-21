"""Prometheus Metrics for AI Agent Monitoring"""

from dataclasses import dataclass
from typing import List, Optional
from functools import wraps
import time
import statistics

# Try to import prometheus_client, provide fallback if not installed
try:
    from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

    PROMETHEUS_AVAILABLE = True
except ImportError:
    PROMETHEUS_AVAILABLE = False

    # Fallback stubs
    class Counter:
        def __init__(self, *args, **kwargs):
            pass

        def labels(self, **kwargs):
            return self

        def inc(self, amount=1):
            pass

    class Histogram:
        def __init__(self, *args, **kwargs):
            pass

        def labels(self, **kwargs):
            return self

        def observe(self, value):
            pass

    class Gauge:
        def __init__(self, *args, **kwargs):
            pass

        def inc(self):
            pass

        def dec(self):
            pass

    def generate_latest():
        return b""

    CONTENT_TYPE_LATEST = "text/plain"


# Define metrics
agent_requests_total = Counter(
    "agent_requests_total", "Total number of agent requests", ["status", "agent_type"]
)

agent_duration_seconds = Histogram(
    "agent_duration_seconds",
    "Agent execution duration in seconds",
    ["agent_type"],
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0, 120.0],
)

agent_tokens_total = Counter("agent_tokens_total", "Total tokens consumed", ["type", "model"])

agent_cost_dollars = Counter("agent_cost_dollars_total", "Total cost in dollars", ["model"])

agent_active_requests = Gauge("agent_active_requests", "Number of currently active agent requests")

llm_calls_total = Counter("llm_calls_total", "Total LLM API calls", ["model", "status"])

tool_calls_total = Counter("tool_calls_total", "Total tool invocations", ["tool_name", "status"])


# Gemini pricing (per 1M tokens)
MODEL_PRICING = {
    "gemini-2.5-flash": {"input": 0.075, "output": 0.30},
    "gemini-1.5-flash": {"input": 0.075, "output": 0.30},
    "gemini-1.5-pro": {"input": 1.25, "output": 5.00},
}


def calculate_cost(prompt_tokens: int, completion_tokens: int, model: str) -> float:
    """Calculate cost based on token usage and model"""
    pricing = MODEL_PRICING.get(model, MODEL_PRICING["gemini-2.5-flash"])
    input_cost = (prompt_tokens / 1_000_000) * pricing["input"]
    output_cost = (completion_tokens / 1_000_000) * pricing["output"]
    return input_cost + output_cost


def track_llm_call(model: str, prompt_tokens: int, completion_tokens: int, success: bool = True):
    """Track LLM API call metrics"""
    status = "success" if success else "error"
    llm_calls_total.labels(model=model, status=status).inc()

    if success:
        agent_tokens_total.labels(type="input", model=model).inc(prompt_tokens)
        agent_tokens_total.labels(type="output", model=model).inc(completion_tokens)
        cost = calculate_cost(prompt_tokens, completion_tokens, model)
        agent_cost_dollars.labels(model=model).inc(cost)


def track_tool_call(tool_name: str, success: bool = True):
    """Track tool invocation"""
    status = "success" if success else "error"
    tool_calls_total.labels(tool_name=tool_name, status=status).inc()


@dataclass
class AgentMetrics:
    """Custom metrics collector for agent runs"""

    total_duration_ms: float
    step_durations_ms: List[float]
    total_tokens: int
    prompt_tokens: int
    completion_tokens: int
    tool_calls: int
    iterations: int
    success: bool
    error_type: Optional[str] = None
    model: str = "gemini-2.5-flash"

    @property
    def cost_estimate(self) -> float:
        return calculate_cost(self.prompt_tokens, self.completion_tokens, self.model)

    @property
    def avg_step_duration_ms(self) -> float:
        return statistics.mean(self.step_durations_ms) if self.step_durations_ms else 0

    @property
    def tokens_per_second(self) -> float:
        duration_s = self.total_duration_ms / 1000
        return self.completion_tokens / duration_s if duration_s > 0 else 0

    def to_dict(self) -> dict:
        return {
            "duration_ms": self.total_duration_ms,
            "avg_step_duration_ms": self.avg_step_duration_ms,
            "total_tokens": self.total_tokens,
            "cost_usd": round(self.cost_estimate, 6),
            "tokens_per_second": round(self.tokens_per_second, 2),
            "tool_calls": self.tool_calls,
            "iterations": self.iterations,
            "success": self.success,
        }


class MetricsCollector:
    """Collect metrics during agent execution"""

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.start_time = None
        self.step_times = []
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.tool_calls = 0

    def start(self):
        self.start_time = time.time()

    def record_step(self):
        if self.start_time:
            self.step_times.append(time.time())

    def add_tokens(self, prompt_tokens: int, completion_tokens: int):
        self.prompt_tokens += prompt_tokens
        self.completion_tokens += completion_tokens

    def add_tool_call(self):
        self.tool_calls += 1

    def finish(self, success: bool = True, error: Optional[Exception] = None) -> AgentMetrics:
        total_duration = (time.time() - self.start_time) * 1000 if self.start_time else 0

        step_durations = []
        for i in range(1, len(self.step_times)):
            duration = (self.step_times[i] - self.step_times[i - 1]) * 1000
            step_durations.append(duration)

        return AgentMetrics(
            total_duration_ms=total_duration,
            step_durations_ms=step_durations,
            total_tokens=self.prompt_tokens + self.completion_tokens,
            prompt_tokens=self.prompt_tokens,
            completion_tokens=self.completion_tokens,
            tool_calls=self.tool_calls,
            iterations=len(step_durations),
            success=success,
            error_type=type(error).__name__ if error else None,
            model=self.model,
        )


def get_metrics() -> bytes:
    """Get Prometheus metrics for /metrics endpoint"""
    if PROMETHEUS_AVAILABLE:
        return generate_latest()
    return b"# Prometheus client not installed\n"


def get_metrics_content_type() -> str:
    return CONTENT_TYPE_LATEST if PROMETHEUS_AVAILABLE else "text/plain"
