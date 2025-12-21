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


class TestNutritionistAgent:
    """Tests for NutritionistAgent."""

    @patch("src.agent.nutrition_agent.llm_json")
    def test_run_with_llm_response(self, mock_llm):
        """Test agent run with successful LLM response."""
        from src.agent.nutrition_agent import NutritionistAgent
        from src.agent.tools import NutritionTools

        mock_llm.return_value = {"Salad": {"score": 0.9, "reason": "Good balance"}}
        mock_rag = MagicMock()
        mock_rag.search.return_value = [
            {"name": "Salad", "calories": 350, "protein": 25, "carbs": 20, "fat": 15}
        ]

        agent = NutritionistAgent(
            "nutritionist",
            rag=mock_rag,
            tools={"nutrition": NutritionTools()}
        )
        result = agent.run({"calories": 2000, "protein_min": 50})

        assert "Salad" in result
        mock_rag.search.assert_called_once()

    @patch("src.agent.nutrition_agent.llm_json")
    def test_run_fallback_to_tools(self, mock_llm):
        """Test agent falls back to tools when LLM fails."""
        from src.agent.nutrition_agent import NutritionistAgent
        from src.agent.tools import NutritionTools

        mock_llm.return_value = None  # LLM fails
        mock_rag = MagicMock()
        mock_rag.search.return_value = [
            {"name": "Salad", "calories": 350, "protein": 25, "carbs": 20, "fat": 15}
        ]

        agent = NutritionistAgent(
            "nutritionist",
            rag=mock_rag,
            tools={"nutrition": NutritionTools()}
        )
        result = agent.run({"calories": 2000, "protein_min": 50})

        assert "Salad" in result
        assert "score" in result["Salad"]

    def test_run_no_recipes(self):
        """Test agent returns empty when no recipes found."""
        from src.agent.nutrition_agent import NutritionistAgent

        mock_rag = MagicMock()
        mock_rag.search.return_value = []

        agent = NutritionistAgent("nutritionist", rag=mock_rag)
        result = agent.run({"calories": 2000})

        assert result == {}


class TestBudgetAgent:
    """Tests for BudgetAgent."""

    @patch("src.agent.budget_agent.llm_json")
    def test_run_with_llm_response(self, mock_llm):
        """Test agent run with successful LLM response."""
        from src.agent.budget_agent import BudgetAgent
        from src.agent.tools import BudgetTools

        mock_llm.return_value = {"Pasta": {"score": 0.85, "cost": 3.5}}
        mock_rag = MagicMock()
        mock_rag.search.return_value = [
            {"name": "Pasta", "cost": 3.5, "ingredients": ["pasta", "tomato"]}
        ]

        agent = BudgetAgent(
            "budget",
            rag=mock_rag,
            tools={"budget": BudgetTools()}
        )
        result = agent.run({"budget": 70, "household_size": 1})

        assert "Pasta" in result
        mock_rag.search.assert_called_once()

    @patch("src.agent.budget_agent.llm_json")
    def test_run_fallback_to_tools(self, mock_llm):
        """Test agent falls back to tools when LLM fails."""
        from src.agent.budget_agent import BudgetAgent
        from src.agent.tools import BudgetTools

        mock_llm.return_value = None  # LLM fails
        mock_rag = MagicMock()
        mock_rag.search.return_value = [
            {"name": "Pasta", "cost": 3.5, "ingredients": ["pasta", "tomato"]}
        ]

        agent = BudgetAgent(
            "budget",
            rag=mock_rag,
            tools={"budget": BudgetTools()}
        )
        result = agent.run({"budget": 70, "household_size": 2})

        assert "Pasta" in result
        assert "score" in result["Pasta"]

    def test_run_no_recipes(self):
        """Test agent returns empty when no recipes found."""
        from src.agent.budget_agent import BudgetAgent

        mock_rag = MagicMock()
        mock_rag.search.return_value = []

        agent = BudgetAgent("budget", rag=mock_rag)
        result = agent.run({"budget": 50})

        assert result == {}


class TestCuratorAgent:
    """Tests for RecipeCuratorAgent."""

    @patch("src.agent.curator_agent.llm_json")
    def test_run_with_llm_response(self, mock_llm):
        """Test curator selects meals with LLM."""
        from src.agent.curator_agent import RecipeCuratorAgent
        from src.agent.tools import RecipeTools

        mock_llm.return_value = {"selected_meals": ["Salad", "Pasta"]}
        mock_rag = MagicMock()
        mock_rag.get_all.return_value = [
            {"name": "Salad", "calories": 300, "protein": 20, "tags": "healthy"},
            {"name": "Pasta", "calories": 500, "protein": 15, "tags": "italian"},
        ]

        agent = RecipeCuratorAgent(
            "curator",
            rag=mock_rag,
            tools={"recipes": RecipeTools()}
        )

        result = agent.run({"preferences": "healthy"})

        assert result is not None
        assert "selected_meals" in result

    @patch("src.agent.curator_agent.llm_json")
    def test_run_fallback_to_tools(self, mock_llm):
        """Test curator falls back to tool selection."""
        from src.agent.curator_agent import RecipeCuratorAgent
        from src.agent.tools import RecipeTools

        mock_llm.return_value = None  # LLM fails
        mock_rag = MagicMock()
        mock_rag.get_all.return_value = [
            {"name": "Salad", "calories": 300, "protein": 20, "tags": "healthy", "prep_time": 15},
            {"name": "Pasta", "calories": 500, "protein": 15, "tags": "italian", "prep_time": 25},
        ]

        agent = RecipeCuratorAgent(
            "curator",
            rag=mock_rag,
            tools={"recipes": RecipeTools()}
        )

        result = agent.run(
            {"preferences": "healthy"},
            nutrition_scores={"Salad": {"score": 0.9}, "Pasta": {"score": 0.7}},
            budget_scores={"Salad": {"score": 0.8}, "Pasta": {"score": 0.9}}
        )

        assert "selected_meals" in result
        assert isinstance(result["selected_meals"], list)


class TestSchedulerAgent:
    """Tests for SchedulerAgent."""

    @patch("src.agent.scheduler_agent.llm_json")
    def test_run_builds_schedule(self, mock_llm):
        """Test scheduler builds weekly plan."""
        from src.agent.scheduler_agent import SchedulerAgent
        from src.agent.tools import ScheduleTools

        mock_llm.return_value = None  # Force tool fallback
        mock_rag = MagicMock()
        mock_rag.get_all.return_value = [
            {"name": "Salad", "ingredients": ["lettuce", "tomato"], "cost": 5.0},
            {"name": "Pasta", "ingredients": ["pasta", "sauce"], "cost": 4.0},
            {"name": "Soup", "ingredients": ["vegetables", "broth"], "cost": 3.0},
        ]

        agent = SchedulerAgent(
            "scheduler",
            rag=mock_rag,
            tools={"schedule": ScheduleTools()}
        )

        result = agent.run(
            {"household_size": 1, "meals_per_day": 3},
            meals=["Salad", "Pasta", "Soup"]
        )

        assert "weekly_plan" in result
        assert "shopping_list" in result
        assert "monday" in result["weekly_plan"]

    @patch("src.agent.scheduler_agent.llm_json")
    def test_run_with_llm_response(self, mock_llm):
        """Test scheduler with LLM-provided plan."""
        from src.agent.scheduler_agent import SchedulerAgent
        from src.agent.tools import ScheduleTools

        mock_llm.return_value = {
            "weekly_plan": {
                "monday": {"breakfast": "Salad", "lunch": "Pasta", "dinner": "Soup"},
                "tuesday": {"breakfast": "Pasta", "lunch": "Soup", "dinner": "Salad"},
                "wednesday": {"breakfast": "Soup", "lunch": "Salad", "dinner": "Pasta"},
                "thursday": {"breakfast": "Salad", "lunch": "Pasta", "dinner": "Soup"},
                "friday": {"breakfast": "Pasta", "lunch": "Soup", "dinner": "Salad"},
                "saturday": {"breakfast": "Soup", "lunch": "Salad", "dinner": "Pasta"},
                "sunday": {"breakfast": "Salad", "lunch": "Pasta", "dinner": "Soup"},
            }
        }
        mock_rag = MagicMock()
        mock_rag.get_all.return_value = [
            {"name": "Salad", "ingredients": ["lettuce", "tomato"], "cost": 5.0},
            {"name": "Pasta", "ingredients": ["pasta", "sauce"], "cost": 4.0},
            {"name": "Soup", "ingredients": ["vegetables", "broth"], "cost": 3.0},
        ]

        agent = SchedulerAgent(
            "scheduler",
            rag=mock_rag,
            tools={"schedule": ScheduleTools()}
        )

        result = agent.run(
            {"household_size": 1, "meals_per_day": 3},
            meals=["Salad", "Pasta", "Soup"]
        )

        assert "weekly_plan" in result
        assert "shopping_list" in result
