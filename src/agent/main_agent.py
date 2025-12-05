"""Main Agent - Orchestrates the multi-agent meal planning pipeline"""
import os
from typing import Dict, Optional, Callable

from src.agent.curator_agent import RecipeCuratorAgent
from src.agent.nutrition_agent import NutritionistAgent
from src.agent.scheduler_agent import SchedulerAgent
from src.agent.budget_agent import BudgetAgent
from src.agent.tools import NutritionTools, BudgetTools, RecipeTools, ScheduleTools
from src.agent.profile_matcher import (
    process_user_input,
    match_profile,
    profile_to_request,
    load_profiles,
    get_profile_by_id
)
from src.agent.thought_stream import ThoughtStream, ThoughtType
from src.rag.vector_store import RecipeRAG
from src.monitoring.logging import AgentLogger

logger = AgentLogger("main_agent")


class MainAgent:
    def __init__(self, version="latest", recipes_path="src/data/recipes.json",
                 profiles_path="src/data/user_profiles.json",
                 thought_callback: Callable = None):
        """
        Initialize the main agent with all sub-agents.

        Args:
            version: Prompt version to use
            recipes_path: Path to recipes JSON file
            profiles_path: Path to user profiles JSON file
            thought_callback: Optional callback for real-time thought updates
        """
        # Store paths
        self.profiles_path = profiles_path
        self.thought_callback = thought_callback

        # Initialize thought stream
        self.thought_stream = ThoughtStream(callback=thought_callback)

        # Try to connect to database
        self.db_service = None
        try:
            database_url = os.getenv("DATABASE_URL")
            if database_url:
                from src.database.service import DatabaseService
                self.db_service = DatabaseService(database_url)
                self.thought_stream.set_database(self.db_service)
                logger.info("database_initialized")
        except Exception as e:
            logger.warning("database_init_failed", error=str(e))

        # Initialize shared RAG instance
        self.rag = RecipeRAG(recipes_path)

        # Initialize agents with RAG
        self.nutrition = NutritionistAgent(
            "nutritionist", version,
            tools={"nutrition": NutritionTools()},
            rag=self.rag
        )
        self.budget = BudgetAgent(
            "budget", version,
            tools={"budget": BudgetTools()},
            rag=self.rag
        )
        self.curator = RecipeCuratorAgent(
            "curator", version,
            tools={"recipes": RecipeTools()},
            rag=self.rag
        )
        self.scheduler = SchedulerAgent(
            "scheduler", version,
            tools={"schedule": ScheduleTools()},
            rag=self.rag
        )

    def get_available_profiles(self) -> list:
        """Return list of available user profiles."""
        # Try database first
        if self.db_service and self.db_service.is_connected():
            profiles = self.db_service.get_all_profiles()
            if profiles:
                return profiles
        return load_profiles(self.profiles_path)

    def run_with_profile_id(self, profile_id: str, additional_preferences: str = "") -> dict:
        """
        Run meal planning pipeline with a specific profile ID.

        Args:
            profile_id: ID of the profile to use (e.g., "student_budget")
            additional_preferences: Extra preferences to add

        Returns:
            Complete meal plan result
        """
        self.thought_stream.thinking(
            "main",
            f"Loading profile: {profile_id}"
        )

        # Try database first
        profile = None
        if self.db_service and self.db_service.is_connected():
            profile = self.db_service.get_profile_by_id(profile_id)

        if not profile:
            profile = get_profile_by_id(profile_id, self.profiles_path)

        if not profile:
            self.thought_stream.error("main", f"Profile '{profile_id}' not found")
            raise ValueError(f"Profile '{profile_id}' not found")

        self.thought_stream.observation(
            "main",
            f"Found profile: {profile.get('name', profile_id)}"
        )

        user_request = profile_to_request(profile, additional_preferences)
        return self.run(user_request)

    def run_with_natural_language(self, user_input: str) -> dict:
        """
        Run meal planning pipeline from natural language input.

        The system will automatically match the input to the best user profile.

        Args:
            user_input: Natural language request (e.g., "I'm a student on a budget")

        Returns:
            Complete meal plan result with matched profile info
        """
        self.thought_stream.thinking(
            "main",
            f"Processing natural language request: {user_input[:50]}..."
        )

        # Process input to get user request with matched profile
        user_request = process_user_input(user_input, self.profiles_path)

        self.thought_stream.observation(
            "main",
            f"Matched to profile: {user_request.get('profile_name', 'Unknown')}"
        )

        # Run the pipeline
        result = self.run(user_request)

        # Add profile info to result
        result["matched_profile"] = {
            "id": user_request.get("profile_id"),
            "name": user_request.get("profile_name")
        }

        return result

    def run(self, user_request: dict) -> dict:
        """
        Run the full meal planning pipeline.

        Args:
            user_request: Dict containing user constraints:
                - calories: Target daily calories
                - budget: Weekly budget in euros
                - preferences: Dietary preferences string
                - dietary_restrictions: List of restrictions
                - household_size: Number of people
                - protein_min: Minimum protein target (optional)
                - carbs_max: Maximum carbs target (optional)
                - max_prep_time: Maximum prep time in minutes (optional)

        Returns:
            Complete meal plan with nutrition analysis, budget analysis,
            selected meals, weekly plan, and shopping list
        """
        # Reset thought stream for new run
        self.thought_stream.clear()

        self.thought_stream.thinking(
            "main",
            f"Starting meal planning for {user_request.get('profile_name', 'user')}"
        )
        self.thought_stream.observation(
            "main",
            f"Budget: EUR{user_request.get('budget', 50)}/week, "
            f"Calories: {user_request.get('calories', 2000)}/day, "
            f"Household: {user_request.get('household_size', 1)} people"
        )

        # Step 1: Get nutrition scores
        self.thought_stream.next_step()
        self.thought_stream.action(
            "nutritionist",
            "Analyzing recipes for nutritional value..."
        )
        nutrition_scores = self.nutrition.run(user_request)
        self.thought_stream.observation(
            "nutritionist",
            f"Evaluated {len(nutrition_scores)} recipes for nutrition"
        )

        # Step 2: Get budget scores
        self.thought_stream.next_step()
        self.thought_stream.action(
            "budget",
            "Evaluating recipe costs against budget..."
        )
        budget_scores = self.budget.run(user_request)
        self.thought_stream.observation(
            "budget",
            f"Evaluated {len(budget_scores)} recipes for budget fit"
        )

        # Step 3: Curator selects best meals
        self.thought_stream.next_step()
        self.thought_stream.action(
            "curator",
            "Selecting optimal meals based on nutrition and budget scores..."
        )
        curated = self.curator.run(
            user_request,
            nutrition_scores=nutrition_scores,
            budget_scores=budget_scores
        )
        selected_count = len(curated.get("selected_meals", []))
        self.thought_stream.observation(
            "curator",
            f"Selected {selected_count} meals for the week"
        )

        # Step 4: Scheduler builds weekly plan
        self.thought_stream.next_step()
        self.thought_stream.action(
            "scheduler",
            "Building weekly meal schedule and shopping list..."
        )
        schedule = self.scheduler.run(
            user_request,
            selected_meals=curated["selected_meals"]
        )
        self.thought_stream.observation(
            "scheduler",
            f"Created 7-day plan with {len(schedule.get('shopping_list', []))} shopping items"
        )

        # Calculate summary statistics
        total_cost = self._calculate_total_cost(schedule.get("weekly_plan", {}))
        household_size = user_request.get("household_size", 1)

        # Use shopping_total from schedule if available, otherwise use calculated cost
        shopping_total = schedule.get("shopping_total", total_cost)

        # Final result
        self.thought_stream.next_step()
        self.thought_stream.result(
            "main",
            f"Meal plan complete - Total cost: EUR{round(shopping_total * household_size, 2)}"
        )

        result = {
            "user_profile": {
                "id": user_request.get("profile_id", "custom"),
                "name": user_request.get("profile_name", "Custom Profile"),
                "calories_target": user_request.get("calories", 2000),
                "budget_weekly": user_request.get("budget", 50),
                "household_size": household_size,
                "dietary_restrictions": user_request.get("dietary_restrictions", []),
                "goals": user_request.get("goals", [])
            },
            "nutrition_analysis": nutrition_scores,
            "budget_analysis": budget_scores,
            "selected_meals": curated["selected_meals"],
            "weekly_plan": schedule["weekly_plan"],
            "shopping_list": schedule["shopping_list"],
            "shopping_total": shopping_total,
            "summary": {
                "total_weekly_cost": round(shopping_total * household_size, 2),
                "cost_per_person": round(shopping_total, 2),
                "budget_remaining": round(user_request.get("budget", 50) - (shopping_total * household_size), 2),
                "meals_planned": len(curated["selected_meals"])
            },
            "thought_process": self.thought_stream.get_all()
        }

        # Save to database if available
        if self.db_service and self.db_service.is_connected():
            try:
                plan_id = self.db_service.save_meal_plan(
                    result,
                    profile_id=user_request.get("profile_id")
                )
                result["plan_id"] = plan_id
                logger.info("meal_plan_saved", plan_id=plan_id)
            except Exception as e:
                logger.warning("meal_plan_save_failed", error=str(e))

        return result

    def get_thought_process(self) -> list:
        """Get the thought process from the last run"""
        return self.thought_stream.get_all()

    def get_formatted_thoughts(self) -> str:
        """Get formatted string of thought process"""
        return self.thought_stream.get_formatted()

    def _calculate_total_cost(self, weekly_plan: dict) -> float:
        """Calculate total cost from weekly plan."""
        total = 0.0
        for day, meals in weekly_plan.items():
            if isinstance(meals, dict):
                for meal_type, meal in meals.items():
                    if isinstance(meal, dict):
                        total += meal.get("cost", 0)
            elif isinstance(meals, str):
                # Simple meal name, lookup cost from RAG
                recipes = self.rag.get_all() if self.rag else []
                for r in recipes:
                    if r.get("name") == meals:
                        total += r.get("cost", 0)
                        break
        return total
