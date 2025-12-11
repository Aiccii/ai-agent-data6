"""Unit tests for agent core functionality."""
import pytest
from unittest.mock import patch, MagicMock
from src.agent.core import BaseAgent, llm_json


class TestLlmJson:
    """Tests for llm_json helper."""

    @patch("src.agent.core.llm")
    def test_parse_clean_json(self, mock_llm):
        """Test parsing clean JSON response."""
        mock_llm.return_value = '{"key": "value"}'
        result = llm_json("test prompt")
        assert result == {"key": "value"}

    @patch("src.agent.core.llm")
    def test_parse_json_with_markdown(self, mock_llm):
        """Test parsing JSON wrapped in markdown code blocks."""
        mock_llm.return_value = '```json\n{"key": "value"}\n```'
        result = llm_json("test prompt")
        assert result == {"key": "value"}

    @patch("src.agent.core.llm")
    def test_parse_invalid_json(self, mock_llm):
        """Test handling invalid JSON."""
        mock_llm.return_value = "not valid json"
        result = llm_json("test prompt")
        assert result == {}


class TestBaseAgent:
    """Tests for BaseAgent class."""

    def test_base_agent_is_abstract(self):
        """Test that BaseAgent cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseAgent("test")

    def test_format_recipes(self):
        """Test recipe formatting."""
        class ConcreteAgent(BaseAgent):
            def run(self, user_request, meals):
                pass

        agent = ConcreteAgent("test")
        recipes = [
            {"name": "Salad", "calories": 300, "protein": 15, "cost": 5.0},
            {"name": "Soup", "calories": 200, "protein": 10, "cost": 3.0}
        ]
        formatted = agent.format_recipes(recipes)
        assert "Salad" in formatted
        assert "300 cal" in formatted
        assert "€5.0" in formatted


class TestAgentInitialization:
    """Tests for agent initialization."""

    def test_agent_loads_prompts(self):
        """Test that agent loads system prompts."""
        class ConcreteAgent(BaseAgent):
            def run(self, user_request, meals):
                pass

        agent = ConcreteAgent("nutritionist", version="latest")
        # Should have loaded a prompt (may be empty if name doesn't match)
        assert hasattr(agent, "system_prompt")

    def test_agent_accepts_tools(self):
        """Test that agent accepts tool injection."""
        class ConcreteAgent(BaseAgent):
            def run(self, user_request, meals):
                pass

        mock_tool = MagicMock()
        agent = ConcreteAgent("test", tools={"mock": mock_tool})
        assert "mock" in agent.tools


class TestAgentWithRAG:
    """Tests for agent with RAG integration."""

    def test_agent_accepts_rag(self):
        """Test that agent accepts RAG instance."""
        class ConcreteAgent(BaseAgent):
            def run(self, user_request, meals):
                pass

        mock_rag = MagicMock()
        agent = ConcreteAgent("test", rag=mock_rag)
        assert agent.rag == mock_rag
