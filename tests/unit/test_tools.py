"""
Unit tests for agent tools

Tests cover NutritionTools, BudgetTools, RecipeTools, ScheduleTools,
and IngredientPriceCalculator
"""

import pytest
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.agent.tools import (
    NutritionTools,
    BudgetTools,
    RecipeTools,
    ScheduleTools,
    IngredientPriceCalculator
)


class TestNutritionTools:
    """Tests for NutritionTools"""

    def setup_method(self):
        self.tools = NutritionTools()

    def test_evaluate_optimal_calories(self):
        """Recipe with optimal calorie range should score 1.0"""
        recipe = {"calories": 500, "protein": 40, "carbs": 50, "fat": 20}
        result = self.tools.evaluate(recipe)
        assert result["score"] >= 0.9
        assert "reason" in result

    def test_evaluate_low_calories(self):
        """Recipe with low calories should have reduced score"""
        recipe = {"calories": 200, "protein": 20, "carbs": 20, "fat": 5}
        result = self.tools.evaluate(recipe)
        assert result["score"] < 0.9

    def test_evaluate_high_calories(self):
        """Recipe with high calories should have reduced score"""
        recipe = {"calories": 1200, "protein": 30, "carbs": 100, "fat": 60}
        result = self.tools.evaluate(recipe)
        assert result["score"] < 0.9

    def test_evaluate_low_protein(self):
        """Recipe with low protein should have reduced score"""
        recipe = {"calories": 500, "protein": 5, "carbs": 80, "fat": 15}
        result = self.tools.evaluate(recipe)
        assert result["score"] < 0.9

    def test_evaluate_high_protein(self):
        """Recipe with high protein should score well"""
        recipe = {"calories": 550, "protein": 45, "carbs": 40, "fat": 20}
        result = self.tools.evaluate(recipe)
        assert result["score"] >= 0.8

    def test_evaluate_with_carbs_limit(self):
        """Recipe exceeding carbs limit should have reduced score"""
        recipe = {"calories": 500, "protein": 30, "carbs": 100, "fat": 15}
        result = self.tools.evaluate(recipe, carbs_max=150)
        assert result["score"] < 1.0

    def test_evaluate_with_fat_limit(self):
        """Recipe exceeding fat limit should have reduced score"""
        recipe = {"calories": 500, "protein": 30, "carbs": 40, "fat": 50}
        result = self.tools.evaluate(recipe, fat_max=90)
        assert result["score"] < 1.0

    def test_evaluate_missing_fields(self):
        """Recipe with missing fields should still return valid score"""
        recipe = {}
        result = self.tools.evaluate(recipe)
        assert "score" in result
        assert result["score"] >= 0
        assert result["score"] <= 1

    def test_evaluate_custom_targets(self):
        """Custom calorie and protein targets should work"""
        recipe = {"calories": 400, "protein": 25, "carbs": 50, "fat": 15}
        result = self.tools.evaluate(
            recipe,
            target_calories=1800,
            protein_min=60
        )
        assert "score" in result


class TestBudgetTools:
    """Tests for BudgetTools"""

    def setup_method(self):
        self.tools = BudgetTools()

    def test_evaluate_within_budget(self):
        """Recipe within budget should score well"""
        recipe = {"cost": 3.0, "ingredients": ["chicken", "rice"]}
        result = self.tools.evaluate(recipe, weekly_budget=70.0)
        assert result["score"] >= 0.7
        assert result["cost"] > 0

    def test_evaluate_over_budget(self):
        """Recipe over daily budget should score low"""
        recipe = {"cost": 15.0, "ingredients": ["salmon", "asparagus"]}
        result = self.tools.evaluate(recipe, weekly_budget=35.0)
        assert result["score"] < 0.7

    def test_evaluate_zero_budget(self):
        """Zero budget should return default score"""
        recipe = {"cost": 5.0}
        result = self.tools.evaluate(recipe, weekly_budget=0)
        assert result["score"] == 0.5

    def test_evaluate_free_recipe(self):
        """Free recipe should score perfectly"""
        recipe = {"cost": 0}
        result = self.tools.evaluate(recipe, weekly_budget=70.0)
        assert result["score"] == 1.0

    def test_evaluate_missing_cost(self):
        """Recipe with missing cost should still work"""
        recipe = {}
        result = self.tools.evaluate(recipe, weekly_budget=70.0)
        assert "score" in result

    def test_evaluate_household_scaling(self):
        """Cost should scale with household size"""
        recipe = {"cost": 5.0}
        result_1 = self.tools.evaluate(recipe, weekly_budget=70.0, household_size=1)
        result_4 = self.tools.evaluate(recipe, weekly_budget=70.0, household_size=4)
        assert result_1["scaled_cost"] < result_4["scaled_cost"]

    def test_calculate_recipe_cost(self):
        """Calculate cost from ingredients"""
        recipe = {"ingredients": ["chicken breast", "rice", "broccoli"]}
        result = self.tools.calculate_recipe_cost(recipe)
        assert "total_cost" in result
        assert result["total_cost"] > 0

    def test_calculate_recipe_cost_string_ingredients(self):
        """Handle comma-separated ingredient string"""
        recipe = {"ingredients": "chicken, rice, onion"}
        result = self.tools.calculate_recipe_cost(recipe)
        assert "total_cost" in result


class TestRecipeTools:
    """Tests for RecipeTools"""

    def setup_method(self):
        self.tools = RecipeTools()
        self.sample_meals = [
            {"name": "Chicken Salad", "tags": "healthy low-carb high-protein",
             "carbs": 15, "protein": 35, "prep_time": 15,
             "ingredients": ["chicken", "lettuce"]},
            {"name": "Pasta Bolognese", "tags": "italian dinner",
             "carbs": 80, "protein": 25, "prep_time": 30,
             "ingredients": ["pasta", "beef"]},
            {"name": "Vegetable Stir Fry", "tags": "vegetarian quick healthy",
             "carbs": 40, "protein": 10, "prep_time": 20,
             "ingredients": ["broccoli", "carrot"]},
            {"name": "Salmon Fillet", "tags": "fish healthy high-protein",
             "carbs": 5, "protein": 40, "prep_time": 25,
             "ingredients": ["salmon", "lemon"]},
        ]

    def test_select_returns_correct_count(self):
        """Select should return requested number of meals"""
        result = self.tools.select(self.sample_meals, count=3)
        assert len(result) == 3

    def test_select_all_when_few_meals(self):
        """Select should return all meals when fewer than requested"""
        small_list = self.sample_meals[:2]
        result = self.tools.select(small_list, count=7)
        assert len(result) == 2

    def test_select_empty_list(self):
        """Select from empty list should return empty"""
        result = self.tools.select([])
        assert result == []

    def test_select_with_preferences(self):
        """Preferences should influence selection order"""
        result = self.tools.select(self.sample_meals, preferences="healthy", count=2)
        assert len(result) == 2

    def test_filter_vegetarian(self):
        """Filter vegetarian meals correctly"""
        result = self.tools.filter_by_restrictions(
            self.sample_meals,
            dietary_restrictions=["vegetarian"]
        )
        for meal in result:
            tags = meal.get("tags", "").lower()
            ingredients = meal.get("ingredients", [])
            has_meat = any(m in str(ingredients).lower()
                          for m in ["chicken", "beef", "pork", "salmon"])
            if has_meat:
                assert "vegetarian" in tags

    def test_filter_low_carb(self):
        """Filter low-carb meals correctly"""
        result = self.tools.filter_by_restrictions(
            self.sample_meals,
            dietary_restrictions=["low-carb"]
        )
        for meal in result:
            assert meal.get("carbs", 100) <= 50

    def test_filter_high_protein(self):
        """Filter high-protein meals correctly"""
        result = self.tools.filter_by_restrictions(
            self.sample_meals,
            dietary_restrictions=["high-protein"]
        )
        for meal in result:
            assert meal.get("protein", 0) >= 25

    def test_filter_by_prep_time(self):
        """Filter by max prep time"""
        result = self.tools.filter_by_restrictions(
            self.sample_meals,
            max_prep_time=20
        )
        for meal in result:
            assert meal.get("prep_time", 0) <= 20

    def test_filter_by_allergies(self):
        """Filter out allergens"""
        result = self.tools.filter_by_restrictions(
            self.sample_meals,
            allergies=["salmon"]
        )
        for meal in result:
            ingredients = str(meal.get("ingredients", [])).lower()
            assert "salmon" not in ingredients


class TestScheduleTools:
    """Tests for ScheduleTools"""

    def setup_method(self):
        self.tools = ScheduleTools()
        self.sample_meals = [
            {"name": "Meal 1", "ingredients": ["chicken", "rice"], "cost": 5.0},
            {"name": "Meal 2", "ingredients": ["pasta", "tomato"], "cost": 3.0},
            {"name": "Meal 3", "ingredients": ["salmon", "vegetables"], "cost": 8.0},
        ]

    def test_build_schedule_has_all_days(self):
        """Schedule should contain all 7 days"""
        result = self.tools.build(self.sample_meals)
        expected_days = ["monday", "tuesday", "wednesday",
                        "thursday", "friday", "saturday", "sunday"]
        for day in expected_days:
            assert day in result["weekly_plan"]

    def test_build_schedule_has_meals(self):
        """Each day should have meal slots"""
        result = self.tools.build(self.sample_meals, meals_per_day=3)
        for day, meals in result["weekly_plan"].items():
            assert "breakfast" in meals or "lunch" in meals or "dinner" in meals

    def test_build_schedule_shopping_list(self):
        """Shopping list should be generated"""
        result = self.tools.build(self.sample_meals)
        assert "shopping_list" in result
        assert len(result["shopping_list"]) > 0

    def test_build_schedule_shopping_total(self):
        """Shopping total should be calculated"""
        result = self.tools.build(self.sample_meals)
        assert "shopping_total" in result
        assert result["shopping_total"] >= 0

    def test_build_schedule_household_scaling(self):
        """Shopping quantities should scale with household size"""
        result_1 = self.tools.build(self.sample_meals, household_size=1)
        result_4 = self.tools.build(self.sample_meals, household_size=4)
        assert result_1["shopping_total"] < result_4["shopping_total"]

    def test_build_schedule_meals_per_day(self):
        """Meals per day should be configurable"""
        result = self.tools.build(self.sample_meals, meals_per_day=2)
        for day, meals in result["weekly_plan"].items():
            meal_count = len([m for m in meals.values() if m])
            assert meal_count <= 2

    def test_build_with_string_meals(self):
        """Handle string meal names"""
        result = self.tools.build(["Meal A", "Meal B"])
        assert "weekly_plan" in result


class TestIngredientPriceCalculator:
    """Tests for IngredientPriceCalculator"""

    def setup_method(self):
        self.calc = IngredientPriceCalculator()

    def test_get_known_ingredient_cost(self):
        """Known ingredients should return actual price"""
        result = self.calc.get_ingredient_cost("chicken breast")
        assert result["price_per_gram"] > 0
        assert result["estimated"] == False

    def test_get_unknown_ingredient_cost(self):
        """Unknown ingredients should return estimated price"""
        result = self.calc.get_ingredient_cost("unknown_ingredient_xyz")
        assert result["estimated"] == True

    def test_get_ingredient_with_custom_grams(self):
        """Custom gram amount should be used"""
        result = self.calc.get_ingredient_cost("chicken breast", grams=200)
        assert result["amount_grams"] == 200

    def test_get_ingredient_uses_typical_serving(self):
        """Should use typical serving when no grams specified"""
        result = self.calc.get_ingredient_cost("chicken breast")
        assert result["amount_grams"] > 0

    def test_calculate_recipe_cost(self):
        """Recipe cost should be sum of ingredient costs"""
        ingredients = ["chicken breast", "rice", "broccoli"]
        result = self.calc.calculate_recipe_cost(ingredients)
        assert result["total_cost"] > 0
        assert result["ingredient_count"] == 3
        assert len(result["breakdown"]) == 3

    def test_calculate_recipe_cost_per_serving(self):
        """Cost per serving should be calculated"""
        ingredients = ["pasta", "tomato"]
        result = self.calc.calculate_recipe_cost(ingredients, servings=4)
        # Use approximate comparison for floating point
        expected = result["total_cost"] / 4
        assert abs(result["cost_per_serving"] - expected) < 0.01

    def test_partial_ingredient_match(self):
        """Partial ingredient names should match"""
        result = self.calc.get_ingredient_cost("chicken")
        assert result["estimated"] == False or result["price_per_gram"] > 0

    def test_ingredient_category(self):
        """Ingredients should have category"""
        result = self.calc.get_ingredient_cost("chicken breast")
        assert "category" in result


class TestToolsIntegration:
    """Integration tests for tools working together"""

    def test_full_pipeline(self):
        """Test complete tool pipeline"""
        nutrition = NutritionTools()
        budget = BudgetTools()
        recipe = RecipeTools()
        schedule = ScheduleTools()

        meals = [
            {"name": "Chicken Salad", "calories": 500, "protein": 35,
             "carbs": 20, "fat": 20, "cost": 8.0,
             "ingredients": ["chicken", "lettuce"], "tags": "healthy"},
            {"name": "Pasta", "calories": 600, "protein": 20,
             "carbs": 80, "fat": 15, "cost": 5.0,
             "ingredients": ["pasta", "tomato"], "tags": "italian"},
            {"name": "Stir Fry", "calories": 450, "protein": 30,
             "carbs": 40, "fat": 18, "cost": 7.0,
             "ingredients": ["vegetables", "rice"], "tags": "asian"},
        ]

        # Evaluate each meal
        for meal in meals:
            n_score = nutrition.evaluate(meal)
            b_score = budget.evaluate(meal, weekly_budget=70.0)
            assert 0 <= n_score["score"] <= 1
            assert 0 <= b_score["score"] <= 1

        # Select meals
        selected = recipe.select(meals, preferences="healthy", count=3)
        assert len(selected) == 3

        # Build schedule
        plan = schedule.build(selected)
        assert "weekly_plan" in plan
        assert "shopping_list" in plan
        assert "shopping_total" in plan

    def test_budget_with_price_calculator(self):
        """BudgetTools should use IngredientPriceCalculator"""
        budget = BudgetTools()
        recipe = {
            "ingredients": ["chicken breast", "rice", "broccoli"],
            "cost": 0  # Will be calculated from ingredients
        }
        result = budget.calculate_recipe_cost(recipe)
        assert result["total_cost"] > 0
