"""Execution Trace for Agent Steps - MLOps Best Practice"""

from dataclasses import dataclass, field
from typing import List, Optional
import uuid
import time


@dataclass
class ExecutionStep:
    """Single step in agent execution"""

    step_id: str
    step_number: int
    agent_name: str
    thought: str
    action: str
    observation: str
    timestamp: float
    duration_ms: float = 0.0


@dataclass
class AgentTrace:
    """Full execution trace for a request"""

    trace_id: str
    request_id: str
    steps: List[ExecutionStep] = field(default_factory=list)
    start_time: float = 0.0
    end_time: float = 0.0
    total_tokens: int = 0
    success: bool = True
    error: Optional[str] = None


class AgentTracer:
    """Tracer for logging full reasoning chains"""

    def __init__(self, request_id: Optional[str] = None):
        self.trace_id = str(uuid.uuid4())
        self.request_id = request_id or str(uuid.uuid4())
        self.steps: List[ExecutionStep] = []
        self.start_time = time.time()
        self._step_start_time = None
        self.total_tokens = 0
        self.success = True
        self.error = None

    def start_step(self):
        """Mark the start of a step for duration tracking"""
        self._step_start_time = time.time()

    def add_step(
        self, agent_name: str, thought: str, action: str, observation: str
    ) -> ExecutionStep:
        """Add a step to the execution trace"""
        duration_ms = 0.0
        if self._step_start_time:
            duration_ms = (time.time() - self._step_start_time) * 1000

        step = ExecutionStep(
            step_id=str(uuid.uuid4()),
            step_number=len(self.steps) + 1,
            agent_name=agent_name,
            thought=thought,
            action=action,
            observation=observation,
            timestamp=time.time(),
            duration_ms=duration_ms,
        )
        self.steps.append(step)
        self._step_start_time = None
        return step

    def add_tokens(self, tokens: int):
        """Track token usage"""
        self.total_tokens += tokens

    def mark_error(self, error: str):
        """Mark the trace as failed"""
        self.success = False
        self.error = error

    def finish(self) -> AgentTrace:
        """Finalize the trace"""
        return AgentTrace(
            trace_id=self.trace_id,
            request_id=self.request_id,
            steps=self.steps,
            start_time=self.start_time,
            end_time=time.time(),
            total_tokens=self.total_tokens,
            success=self.success,
            error=self.error,
        )

    def get_full_trace(self) -> dict:
        """Get trace as dictionary for logging/storage"""
        return {
            "trace_id": self.trace_id,
            "request_id": self.request_id,
            "total_steps": len(self.steps),
            "total_duration_ms": (time.time() - self.start_time) * 1000,
            "total_tokens": self.total_tokens,
            "success": self.success,
            "error": self.error,
            "steps": [
                {
                    "step_id": s.step_id,
                    "step_number": s.step_number,
                    "agent_name": s.agent_name,
                    "thought": s.thought,
                    "action": s.action,
                    "observation": (
                        s.observation[:200] + "..." if len(s.observation) > 200 else s.observation
                    ),
                    "duration_ms": s.duration_ms,
                }
                for s in self.steps
            ],
        }
