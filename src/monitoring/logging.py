"""Structured Logging Setup for Production"""

import logging
import sys

# Try structlog, fall back to standard logging
try:
    import structlog

    STRUCTLOG_AVAILABLE = True
except ImportError:
    STRUCTLOG_AVAILABLE = False


def setup_logging(log_level: str = "INFO", json_output: bool = True):
    """Configure structured logging for the application"""
    level = getattr(logging, log_level.upper(), logging.INFO)

    if STRUCTLOG_AVAILABLE:
        processors = [
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
        ]

        if json_output:
            processors.append(structlog.processors.JSONRenderer())
        else:
            processors.append(structlog.dev.ConsoleRenderer())

        structlog.configure(
            processors=processors,
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            cache_logger_on_first_use=True,
        )

        logging.basicConfig(
            format="%(message)s",
            stream=sys.stdout,
            level=level,
        )
    else:
        logging.basicConfig(
            format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
            stream=sys.stdout,
            level=level,
            datefmt="%Y-%m-%dT%H:%M:%S",
        )


def get_logger(name: str = "agent"):
    """Get a logger instance"""
    if STRUCTLOG_AVAILABLE:
        return structlog.get_logger(name)
    return logging.getLogger(name)


class AgentLogger:
    """Structured logger for agent operations"""

    def __init__(self, component: str = "agent"):
        self.component = component
        self._logger = get_logger(component)

    def _log(self, level: str, event: str, **kwargs):
        kwargs["component"] = self.component
        msg = f"{event} | {kwargs}" if kwargs else event

        if STRUCTLOG_AVAILABLE:
            log_method = getattr(self._logger, level)
            log_method(event, **kwargs)
        else:
            log_method = getattr(self._logger, level)
            log_method(msg)

    def info(self, event: str, **kwargs):
        self._log("info", event, **kwargs)

    def debug(self, event: str, **kwargs):
        self._log("debug", event, **kwargs)

    def warning(self, event: str, **kwargs):
        self._log("warning", event, **kwargs)

    def error(self, event: str, **kwargs):
        self._log("error", event, **kwargs)

    def agent_started(self, trace_id: str, query: str):
        self.info("agent_started", trace_id=trace_id, query=query[:100])

    def agent_step(self, trace_id: str, step: int, agent_name: str, action: str):
        self.info("agent_step", trace_id=trace_id, step=step, agent_name=agent_name, action=action)

    def llm_call(self, trace_id: str, model: str, prompt_tokens: int, completion_tokens: int):
        self.info(
            "llm_response",
            trace_id=trace_id,
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
        )

    def tool_called(self, trace_id: str, tool_name: str, success: bool = True):
        self.info("tool_called", trace_id=trace_id, tool_name=tool_name, success=success)

    def agent_completed(
        self, trace_id: str, total_steps: int, duration_ms: float, success: bool = True
    ):
        self.info(
            "agent_completed",
            trace_id=trace_id,
            total_steps=total_steps,
            duration_ms=duration_ms,
            success=success,
        )

    def agent_failed(self, trace_id: str, error_type: str, error_message: str, step: int = 0):
        self.error(
            "agent_failed",
            trace_id=trace_id,
            error_type=error_type,
            error_message=error_message,
            step=step,
        )


logger = AgentLogger("agent")
