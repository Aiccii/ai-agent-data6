"""Thought streaming for agent transparency"""

import uuid
import time
from datetime import datetime
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

from src.monitoring.logging import AgentLogger

logger = AgentLogger("thought_stream")


class ThoughtType(Enum):
    """Types of agent thoughts"""

    THINKING = "thinking"  # Agent reasoning
    ACTION = "action"  # Action being taken
    OBSERVATION = "observation"  # Result of action
    RESULT = "result"  # Final result
    ERROR = "error"  # Error occurred


@dataclass
class Thought:
    """Represents a single agent thought"""

    agent_name: str
    thought_type: ThoughtType
    content: str
    step: int = 0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict = field(default_factory=dict)
    duration_ms: float = 0

    def to_dict(self) -> Dict:
        return {
            "agent_name": self.agent_name,
            "thought_type": self.thought_type.value,
            "content": self.content,
            "step": self.step,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
            "duration_ms": self.duration_ms,
        }

    def __str__(self) -> str:
        return f"[{self.thought_type.value.upper()}] [{self.agent_name}] {self.content}"


class ThoughtStream:
    """
    Stream of agent thoughts for transparency.

    Usage:
        stream = ThoughtStream()
        with stream.thinking("nutritionist", "Evaluating recipe nutrition..."):
            result = evaluate_nutrition(recipe)
        stream.action("nutritionist", "Scoring calorie content")
        stream.observation("nutritionist", f"Score: {score}")
    """

    def __init__(self, session_id: str = None, callback: Callable[[Thought], None] = None):
        self.session_id = session_id or str(uuid.uuid4())[:8]
        self.thoughts: List[Thought] = []
        self.current_step = 0
        self.callback = callback  # Called when new thought is added
        self._start_time = None
        self._db_service = None

    def set_database(self, db_service):
        """Set database service for persistence"""
        self._db_service = db_service

    def _add_thought(self, thought: Thought):
        """Add thought to stream and optionally persist"""
        self.thoughts.append(thought)

        # Call callback if set (for real-time updates)
        if self.callback:
            try:
                self.callback(thought)
            except Exception as e:
                logger.warning("callback_failed", error=str(e))

        # Log the thought
        logger.info(
            "agent_thought",
            session_id=self.session_id,
            agent=thought.agent_name,
            type=thought.thought_type.value,
            content=thought.content[:100],
        )

        # Persist to database if available
        if self._db_service:
            try:
                self._db_service.save_thought(
                    session_id=self.session_id,
                    agent_name=thought.agent_name,
                    step=thought.step,
                    thought_type=thought.thought_type.value,
                    content=thought.content,
                    metadata=thought.metadata,
                )
            except Exception as e:
                logger.warning("thought_persist_failed", error=str(e))

    def thinking(self, agent_name: str, content: str, **metadata):
        """Record a thinking thought"""
        thought = Thought(
            agent_name=agent_name,
            thought_type=ThoughtType.THINKING,
            content=content,
            step=self.current_step,
            metadata=metadata,
        )
        self._add_thought(thought)
        return thought

    def action(self, agent_name: str, content: str, **metadata):
        """Record an action thought"""
        thought = Thought(
            agent_name=agent_name,
            thought_type=ThoughtType.ACTION,
            content=content,
            step=self.current_step,
            metadata=metadata,
        )
        self._add_thought(thought)
        return thought

    def observation(self, agent_name: str, content: str, **metadata):
        """Record an observation thought"""
        thought = Thought(
            agent_name=agent_name,
            thought_type=ThoughtType.OBSERVATION,
            content=content,
            step=self.current_step,
            metadata=metadata,
        )
        self._add_thought(thought)
        return thought

    def result(self, agent_name: str, content: str, **metadata):
        """Record a result thought"""
        thought = Thought(
            agent_name=agent_name,
            thought_type=ThoughtType.RESULT,
            content=content,
            step=self.current_step,
            metadata=metadata,
        )
        self._add_thought(thought)
        return thought

    def error(self, agent_name: str, content: str, **metadata):
        """Record an error thought"""
        thought = Thought(
            agent_name=agent_name,
            thought_type=ThoughtType.ERROR,
            content=content,
            step=self.current_step,
            metadata=metadata,
        )
        self._add_thought(thought)
        return thought

    def next_step(self):
        """Move to next step"""
        self.current_step += 1

    def get_all(self) -> List[Dict]:
        """Get all thoughts as dictionaries"""
        return [t.to_dict() for t in self.thoughts]

    def get_formatted(self) -> str:
        """Get formatted string of all thoughts"""
        lines = []
        for thought in self.thoughts:
            lines.append(str(thought))
        return "\n".join(lines)

    def get_by_agent(self, agent_name: str) -> List[Dict]:
        """Get thoughts for specific agent"""
        return [t.to_dict() for t in self.thoughts if t.agent_name == agent_name]

    def clear(self):
        """Clear all thoughts"""
        self.thoughts = []
        self.current_step = 0


class ThoughtContext:
    """Context manager for timing thoughts"""

    def __init__(
        self,
        stream: ThoughtStream,
        agent_name: str,
        thought_type: ThoughtType,
        content: str,
        **metadata,
    ):
        self.stream = stream
        self.agent_name = agent_name
        self.thought_type = thought_type
        self.content = content
        self.metadata = metadata
        self.start_time = None

    def __enter__(self):
        self.start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        duration_ms = (time.time() - self.start_time) * 1000
        thought = Thought(
            agent_name=self.agent_name,
            thought_type=self.thought_type,
            content=self.content,
            step=self.stream.current_step,
            metadata=self.metadata,
            duration_ms=duration_ms,
        )
        self.stream._add_thought(thought)
        return False


# Global stream for current session (can be overridden per request)
_current_stream: Optional[ThoughtStream] = None


def get_thought_stream() -> ThoughtStream:
    """Get current thought stream or create new one"""
    global _current_stream
    if _current_stream is None:
        _current_stream = ThoughtStream()
    return _current_stream


def set_thought_stream(stream: ThoughtStream):
    """Set current thought stream"""
    global _current_stream
    _current_stream = stream


def clear_thought_stream():
    """Clear current thought stream"""
    global _current_stream
    _current_stream = None
