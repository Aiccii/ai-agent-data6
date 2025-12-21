"""Database service for meal planning persistence"""

import os
import json
from typing import List, Optional, Dict, Any
from contextlib import contextmanager

from src.database.models import (
    Recipe,
    UserProfile,
    Ingredient,
    MealPlan,
    AgentThought,
    get_engine,
    get_session_factory,
    init_db,
    Base,
)
from src.monitoring.logging import AgentLogger

logger = AgentLogger("database")


class DatabaseService:
    """Service for database operations with fallback to JSON files"""

    def __init__(self, database_url: str = None):
        self.database_url = database_url or os.getenv("DATABASE_URL")
        self.engine = None
        self.Session = None
        self.use_database = False

        if self.database_url:
            try:
                self.engine = init_db(self.database_url)
                self.Session = get_session_factory(self.engine)
                self.use_database = True
                logger.info("database_connected", url=self.database_url[:20] + "...")
            except Exception as e:
                logger.warning("database_connection_failed", error=str(e))
                self.use_database = False

    @contextmanager
    def get_session(self):
        """Get database session with automatic cleanup"""
        if not self.use_database:
            yield None
            return

        session = self.Session()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error("database_session_error", error=str(e))
            raise
        finally:
            session.close()

    # Recipe operations
    def get_all_recipes(self) -> List[Dict]:
        """Get all recipes from database or JSON file"""
        if self.use_database:
            with self.get_session() as session:
                if session:
                    recipes = session.query(Recipe).all()
                    if recipes:
                        return [r.to_dict() for r in recipes]

        # Fallback to JSON
        return self._load_json("src/data/recipes.json", default=[])

    def get_recipe_by_name(self, name: str) -> Optional[Dict]:
        """Get recipe by name"""
        if self.use_database:
            with self.get_session() as session:
                if session:
                    recipe = session.query(Recipe).filter(Recipe.name == name).first()
                    if recipe:
                        return recipe.to_dict()

        # Fallback to JSON
        recipes = self._load_json("src/data/recipes.json", default=[])
        for r in recipes:
            if r.get("name") == name:
                return r
        return None

    def save_recipe(self, recipe_data: Dict) -> bool:
        """Save recipe to database"""
        if not self.use_database:
            return False

        with self.get_session() as session:
            if session:
                existing = session.query(Recipe).filter(Recipe.name == recipe_data["name"]).first()

                if existing:
                    for key, value in recipe_data.items():
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                else:
                    recipe = Recipe(**recipe_data)
                    session.add(recipe)

                return True
        return False

    def import_recipes_from_json(self, json_path: str = "src/data/recipes.json") -> int:
        """Import recipes from JSON file to database"""
        if not self.use_database:
            return 0

        recipes = self._load_json(json_path, default=[])
        count = 0

        with self.get_session() as session:
            if session:
                for recipe_data in recipes:
                    existing = (
                        session.query(Recipe).filter(Recipe.name == recipe_data["name"]).first()
                    )

                    if not existing:
                        # Handle tags - convert list to string if needed
                        if isinstance(recipe_data.get("tags"), list):
                            recipe_data["tags"] = ", ".join(recipe_data["tags"])

                        recipe = Recipe(**recipe_data)
                        session.add(recipe)
                        count += 1

        logger.info("recipes_imported", count=count)
        return count

    # User Profile operations
    def get_all_profiles(self) -> List[Dict]:
        """Get all user profiles"""
        if self.use_database:
            with self.get_session() as session:
                if session:
                    profiles = session.query(UserProfile).all()
                    if profiles:
                        return [p.to_dict() for p in profiles]

        # Fallback to JSON
        return self._load_json("src/data/user_profiles.json", default=[])

    def get_profile_by_id(self, profile_id: str) -> Optional[Dict]:
        """Get user profile by ID"""
        if self.use_database:
            with self.get_session() as session:
                if session:
                    profile = (
                        session.query(UserProfile)
                        .filter(UserProfile.profile_id == profile_id)
                        .first()
                    )
                    if profile:
                        return profile.to_dict()

        # Fallback to JSON
        profiles = self._load_json("src/data/user_profiles.json", default=[])
        for p in profiles:
            if p.get("id") == profile_id:
                return p
        return None

    def save_profile(self, profile_data: Dict) -> bool:
        """Save user profile to database"""
        if not self.use_database:
            return False

        with self.get_session() as session:
            if session:
                profile_id = profile_data.get("id") or profile_data.get("profile_id")
                existing = (
                    session.query(UserProfile).filter(UserProfile.profile_id == profile_id).first()
                )

                if existing:
                    for key, value in profile_data.items():
                        db_key = key if key != "id" else "profile_id"
                        if hasattr(existing, db_key):
                            setattr(existing, db_key, value)
                else:
                    # Rename 'id' to 'profile_id' for the model
                    if "id" in profile_data:
                        profile_data["profile_id"] = profile_data.pop("id")
                    profile = UserProfile(**profile_data)
                    session.add(profile)

                return True
        return False

    def import_profiles_from_json(self, json_path: str = "src/data/user_profiles.json") -> int:
        """Import user profiles from JSON file to database"""
        if not self.use_database:
            return 0

        profiles = self._load_json(json_path, default=[])
        count = 0

        with self.get_session() as session:
            if session:
                for profile_data in profiles:
                    profile_id = profile_data.get("id")
                    existing = (
                        session.query(UserProfile)
                        .filter(UserProfile.profile_id == profile_id)
                        .first()
                    )

                    if not existing:
                        # Rename 'id' to 'profile_id'
                        if "id" in profile_data:
                            profile_data["profile_id"] = profile_data.pop("id")
                        profile = UserProfile(**profile_data)
                        session.add(profile)
                        count += 1

        logger.info("profiles_imported", count=count)
        return count

    # Ingredient operations
    def get_all_ingredients(self) -> Dict[str, Dict]:
        """Get all ingredients"""
        if self.use_database:
            with self.get_session() as session:
                if session:
                    ingredients = session.query(Ingredient).all()
                    if ingredients:
                        return {i.name: i.to_dict() for i in ingredients}

        # Fallback to JSON
        data = self._load_json("src/data/ingredients.json", default={})
        return data.get("ingredients", {})

    def get_ingredient(self, name: str) -> Optional[Dict]:
        """Get ingredient by name"""
        if self.use_database:
            with self.get_session() as session:
                if session:
                    ingredient = (
                        session.query(Ingredient).filter(Ingredient.name == name.lower()).first()
                    )
                    if ingredient:
                        return ingredient.to_dict()

        # Fallback to JSON
        ingredients = self.get_all_ingredients()
        return ingredients.get(name.lower())

    def import_ingredients_from_json(self, json_path: str = "src/data/ingredients.json") -> int:
        """Import ingredients from JSON file to database"""
        if not self.use_database:
            return 0

        data = self._load_json(json_path, default={})
        ingredients = data.get("ingredients", {})
        count = 0

        with self.get_session() as session:
            if session:
                for name, ing_data in ingredients.items():
                    existing = (
                        session.query(Ingredient).filter(Ingredient.name == name.lower()).first()
                    )

                    if not existing:
                        ingredient = Ingredient(
                            name=name.lower(),
                            category=ing_data.get("category", "other"),
                            price_per_gram=ing_data.get("price_per_gram", 0.01),
                            typical_serving_grams=ing_data.get("typical_serving_grams", 100),
                            unit=ing_data.get("unit", "g"),
                        )
                        session.add(ingredient)
                        count += 1

        logger.info("ingredients_imported", count=count)
        return count

    # Meal Plan operations
    def save_meal_plan(self, plan_data: Dict, profile_id: str = None) -> int:
        """Save meal plan to database and return the plan ID"""
        if not self.use_database:
            return 0

        with self.get_session() as session:
            if session:
                user_profile_id = None
                if profile_id:
                    profile = (
                        session.query(UserProfile)
                        .filter(UserProfile.profile_id == profile_id)
                        .first()
                    )
                    if profile:
                        user_profile_id = profile.id

                meal_plan = MealPlan(
                    user_profile_id=user_profile_id,
                    weekly_plan=plan_data.get("weekly_plan", {}),
                    shopping_list=plan_data.get("shopping_list", []),
                    shopping_total=plan_data.get("shopping_total", 0),
                    selected_meals=plan_data.get("selected_meals", []),
                    nutrition_analysis=plan_data.get("nutrition_analysis"),
                    budget_analysis=plan_data.get("budget_analysis"),
                )
                session.add(meal_plan)
                session.flush()  # Get the ID
                return meal_plan.id
        return 0

    def get_meal_plan(self, plan_id: int) -> Optional[Dict]:
        """Get meal plan by ID"""
        if not self.use_database:
            return None

        with self.get_session() as session:
            if session:
                plan = session.query(MealPlan).filter(MealPlan.id == plan_id).first()
                if plan:
                    return plan.to_dict()
        return None

    def get_recent_meal_plans(self, limit: int = 10) -> List[Dict]:
        """Get recent meal plans"""
        if not self.use_database:
            return []

        with self.get_session() as session:
            if session:
                plans = (
                    session.query(MealPlan).order_by(MealPlan.created_at.desc()).limit(limit).all()
                )
                return [p.to_dict() for p in plans]
        return []

    # Agent Thought operations
    def save_thought(
        self,
        session_id: str,
        agent_name: str,
        step: int,
        thought_type: str,
        content: str,
        metadata: Dict = None,
    ) -> bool:
        """Save agent thought to database"""
        if not self.use_database:
            return False

        with self.get_session() as session:
            if session:
                thought = AgentThought(
                    session_id=session_id,
                    agent_name=agent_name,
                    step=step,
                    thought_type=thought_type,
                    content=content,
                    extra_data=metadata,
                )
                session.add(thought)
                return True
        return False

    def get_session_thoughts(self, session_id: str) -> List[Dict]:
        """Get all thoughts for a session"""
        if not self.use_database:
            return []

        with self.get_session() as session:
            if session:
                thoughts = (
                    session.query(AgentThought)
                    .filter(AgentThought.session_id == session_id)
                    .order_by(AgentThought.step, AgentThought.created_at)
                    .all()
                )
                return [t.to_dict() for t in thoughts]
        return []

    # Utility methods
    def _load_json(self, path: str, default: Any = None) -> Any:
        """Load data from JSON file"""
        try:
            with open(path, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.warning("json_load_failed", path=path, error=str(e))
            return default if default is not None else {}

    def import_all_from_json(self) -> Dict[str, int]:
        """Import all data from JSON files to database"""
        results = {
            "recipes": self.import_recipes_from_json(),
            "profiles": self.import_profiles_from_json(),
            "ingredients": self.import_ingredients_from_json(),
        }
        logger.info("import_complete", **results)
        return results

    def is_connected(self) -> bool:
        """Check if database is connected"""
        return self.use_database
