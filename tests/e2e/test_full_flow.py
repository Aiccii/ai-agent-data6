"""End-to-end tests for full agent flow

These tests run the complete meal planning pipeline.
Mark with @pytest.mark.e2e to run separately (requires API key).

Run with: pytest -m e2e
"""
import pytest
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))


# Skip all tests if no API key
pytestmark = pytest.mark.skipif(
    not os.getenv("GEMINI_API_KEY"),
    reason="GEMINI_API_KEY not set - skipping E2E tests"
)


@pytest.mark.e2e
class TestMainAgentE2E:
    """End-to-end tests for MainAgent"""

    def test_agent_initialization(self):
        """Test that MainAgent initializes correctly"""
        from src.agent.main_agent import MainAgent

        agent = MainAgent()

        assert agent.rag is not None
        assert agent.nutrition is not None
        assert agent.budget is not None
        assert agent.curator is not None
        assert agent.scheduler is not None
        assert agent.thought_stream is not None

    def test_get_profiles(self):
        """Test getting available profiles"""
        from src.agent.main_agent import MainAgent

        agent = MainAgent()
        profiles = agent.get_available_profiles()

        assert len(profiles) == 5
        profile_ids = [p["id"] for p in profiles]
        assert "student_budget" in profile_ids
        assert "fitness_enthusiast" in profile_ids

    def test_run_with_profile_id(self):
        """Test running with a specific profile ID"""
        from src.agent.main_agent import MainAgent

        agent = MainAgent()
        result = agent.run_with_profile_id("student_budget")

        # Check result structure
        assert "user_profile" in result
        assert "weekly_plan" in result
        assert "shopping_list" in result
        assert "selected_meals" in result
        assert "thought_process" in result

        # Check user profile
        assert result["user_profile"]["id"] == "student_budget"

        # Check weekly plan has 7 days
        assert len(result["weekly_plan"]) == 7

        # Check thought process was captured
        assert len(result["thought_process"]) > 0

    def test_run_with_custom_request(self):
        """Test running with custom request parameters"""
        from src.agent.main_agent import MainAgent

        agent = MainAgent()
        result = agent.run({
            "calories": 1800,
            "budget": 60,
            "household_size": 2,
            "preferences": "healthy quick",
            "dietary_restrictions": [],
            "profile_name": "Test User"
        })

        assert "weekly_plan" in result
        assert "shopping_list" in result
        assert result["user_profile"]["calories_target"] == 1800
        assert result["user_profile"]["budget_weekly"] == 60

    def test_thought_process_tracking(self):
        """Test that thought process is tracked correctly"""
        from src.agent.main_agent import MainAgent

        agent = MainAgent()
        agent.run_with_profile_id("student_budget")

        thoughts = agent.get_thought_process()

        # Check we have thoughts from different agents
        agent_names = set(t["agent_name"] for t in thoughts)
        assert "main" in agent_names
        assert "nutritionist" in agent_names
        assert "budget" in agent_names
        assert "curator" in agent_names
        assert "scheduler" in agent_names

        # Check we have different thought types
        thought_types = set(t["thought_type"] for t in thoughts)
        assert "thinking" in thought_types or "action" in thought_types

    def test_formatted_thoughts(self):
        """Test formatted thought output"""
        from src.agent.main_agent import MainAgent

        agent = MainAgent()
        agent.run_with_profile_id("fitness_enthusiast")

        formatted = agent.get_formatted_thoughts()

        assert len(formatted) > 0
        assert "nutritionist" in formatted.lower() or "budget" in formatted.lower()


@pytest.mark.e2e
class TestToolsE2E:
    """End-to-end tests for tool classes"""

    def test_nutrition_tools_real_evaluation(self):
        """Test NutritionTools with real recipes"""
        from src.agent.tools import NutritionTools
        from src.rag.vector_store import RecipeRAG

        rag = RecipeRAG("src/data/recipes.json")
        recipes = rag.get_all()
        tools = NutritionTools()

        # Evaluate first 5 recipes
        for recipe in recipes[:5]:
            result = tools.evaluate(recipe)
            assert "score" in result
            assert 0 <= result["score"] <= 1
            assert "reason" in result

    def test_budget_tools_real_evaluation(self):
        """Test BudgetTools with real recipes"""
        from src.agent.tools import BudgetTools
        from src.rag.vector_store import RecipeRAG

        rag = RecipeRAG("src/data/recipes.json")
        recipes = rag.get_all()
        tools = BudgetTools()

        # Evaluate first 5 recipes
        for recipe in recipes[:5]:
            result = tools.evaluate(recipe, weekly_budget=70)
            assert "score" in result
            assert "cost" in result
            assert result["score"] >= 0

    def test_schedule_tools_builds_complete_plan(self):
        """Test ScheduleTools builds a complete weekly plan"""
        from src.agent.tools import ScheduleTools
        from src.rag.vector_store import RecipeRAG

        rag = RecipeRAG("src/data/recipes.json")
        recipes = rag.get_all()[:10]
        tools = ScheduleTools()

        result = tools.build(recipes, household_size=2, meals_per_day=3)

        assert "weekly_plan" in result
        assert "shopping_list" in result
        assert "shopping_total" in result

        # Check all days present
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        for day in days:
            assert day in result["weekly_plan"]


@pytest.mark.e2e
class TestRAGE2E:
    """End-to-end tests for RAG system"""

    def test_rag_loads_all_recipes(self):
        """Test RAG loads all recipes"""
        from src.rag.vector_store import RecipeRAG

        rag = RecipeRAG("src/data/recipes.json")
        recipes = rag.get_all()

        assert len(recipes) == 125

    def test_rag_search_returns_relevant(self):
        """Test RAG search returns relevant recipes"""
        from src.rag.vector_store import RecipeRAG

        rag = RecipeRAG("src/data/recipes.json")

        # Search for chicken recipes
        results = rag.search("chicken healthy", top_k=5)

        assert len(results) == 5
        # At least one should have chicken in name or ingredients
        has_chicken = any(
            "chicken" in str(r.get("name", "")).lower() or
            "chicken" in str(r.get("ingredients", [])).lower()
            for r in results
        )
        assert has_chicken

    def test_rag_search_vegetarian(self):
        """Test RAG search for vegetarian meals"""
        from src.rag.vector_store import RecipeRAG

        rag = RecipeRAG("src/data/recipes.json")

        results = rag.search("vegetarian healthy", top_k=5)

        assert len(results) == 5


@pytest.mark.e2e
class TestThoughtStreamE2E:
    """End-to-end tests for thought streaming"""

    def test_thought_stream_captures_all_steps(self):
        """Test thought stream captures all pipeline steps"""
        from src.agent.thought_stream import ThoughtStream, ThoughtType

        stream = ThoughtStream()

        # Simulate agent thoughts
        stream.thinking("main", "Starting meal planning")
        stream.next_step()
        stream.action("nutritionist", "Evaluating recipes")
        stream.observation("nutritionist", "Found 10 good recipes")
        stream.next_step()
        stream.action("budget", "Checking costs")
        stream.result("main", "Plan complete")

        thoughts = stream.get_all()

        assert len(thoughts) == 5
        assert thoughts[0]["thought_type"] == "thinking"
        assert thoughts[-1]["thought_type"] == "result"

    def test_thought_stream_callback(self):
        """Test thought stream callback is called"""
        from src.agent.thought_stream import ThoughtStream

        captured = []

        def callback(thought):
            captured.append(thought)

        stream = ThoughtStream(callback=callback)
        stream.thinking("test", "Test thought")

        assert len(captured) == 1
        assert captured[0].content == "Test thought"
