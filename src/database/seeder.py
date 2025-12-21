"""Database seeder - Spring Boot style data initialization

Seeding modes (controlled by SEED_DATABASE env var):
- "always": Seed data on every startup (clears existing data first)
- "never": Never seed data automatically
- "if-empty": Only seed if database tables are empty (default)
"""

import os
from typing import Dict

from src.database.service import DatabaseService
from src.monitoring.logging import AgentLogger

logger = AgentLogger("database_seeder")


class DatabaseSeeder:
    """Handles database seeding similar to Spring Boot's data initialization"""

    def __init__(self, database_url: str = None):
        self.database_url = database_url or os.getenv("DATABASE_URL")
        self.db_service = None

    def _get_service(self) -> DatabaseService:
        """Get or create database service"""
        if self.db_service is None:
            self.db_service = DatabaseService(self.database_url)
        return self.db_service

    def is_empty(self) -> bool:
        """Check if database tables are empty"""
        service = self._get_service()
        if not service.is_connected():
            return True

        recipes = service.get_all_recipes()
        profiles = service.get_all_profiles()

        # Consider empty if no recipes AND no profiles in database
        # (JSON fallback doesn't count)
        if service.use_database:
            with service.get_session() as session:
                if session:
                    from src.database.models import Recipe, UserProfile

                    recipe_count = session.query(Recipe).count()
                    profile_count = session.query(UserProfile).count()
                    return recipe_count == 0 and profile_count == 0
        return True

    def clear_data(self) -> Dict[str, int]:
        """Clear all seeded data from database (respects foreign key constraints)"""
        service = self._get_service()
        if not service.is_connected():
            logger.warning("database_not_connected", action="clear")
            return {"cleared": False}

        with service.get_session() as session:
            if session:
                from src.database.models import (
                    Recipe,
                    UserProfile,
                    Ingredient,
                    MealPlan,
                    AgentThought,
                )

                # Delete in order respecting foreign keys
                thoughts_deleted = session.query(AgentThought).delete()
                plans_deleted = session.query(MealPlan).delete()
                recipes_deleted = session.query(Recipe).delete()
                profiles_deleted = session.query(UserProfile).delete()
                ingredients_deleted = session.query(Ingredient).delete()

                logger.info(
                    "database_cleared",
                    recipes=recipes_deleted,
                    profiles=profiles_deleted,
                    ingredients=ingredients_deleted,
                    meal_plans=plans_deleted,
                    thoughts=thoughts_deleted,
                )

                return {
                    "recipes_deleted": recipes_deleted,
                    "profiles_deleted": profiles_deleted,
                    "ingredients_deleted": ingredients_deleted,
                    "meal_plans_deleted": plans_deleted,
                    "thoughts_deleted": thoughts_deleted,
                }
        return {"cleared": False}

    def seed(self, mode: str = "if-empty") -> Dict[str, any]:
        """
        Seed database based on mode.

        Args:
            mode: Seeding mode - "always", "never", or "if-empty"

        Returns:
            Dict with seeding results
        """
        mode = mode.lower().strip()

        if mode == "never":
            logger.info("seeding_skipped", reason="mode is 'never'")
            return {"seeded": False, "reason": "Seeding disabled (mode='never')"}

        service = self._get_service()

        if not service.is_connected():
            logger.warning("seeding_skipped", reason="database not connected")
            return {"seeded": False, "reason": "Database not connected"}

        if mode == "if-empty":
            if not self.is_empty():
                logger.info("seeding_skipped", reason="database not empty")
                return {"seeded": False, "reason": "Database already has data"}

        if mode == "always":
            logger.info("seeding_mode_always", action="clearing existing data")
            self.clear_data()

        # Perform seeding
        logger.info("seeding_started", mode=mode)

        results = service.import_all_from_json()

        logger.info(
            "seeding_completed",
            recipes=results.get("recipes", 0),
            profiles=results.get("profiles", 0),
            ingredients=results.get("ingredients", 0),
        )

        return {"seeded": True, "mode": mode, "imported": results}


def seed_database(mode: str = None) -> Dict[str, any]:
    """
    Convenience function to seed database.

    Args:
        mode: Override seeding mode. If None, uses SEED_DATABASE env var.

    Returns:
        Dict with seeding results
    """
    if mode is None:
        mode = os.getenv("SEED_DATABASE", "if-empty")

    seeder = DatabaseSeeder()
    return seeder.seed(mode)
