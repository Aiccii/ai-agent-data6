import json
import re
from pathlib import Path


class IngredientPriceCalculator:
    """Calculate recipe costs using ingredients.json price-per-gram data."""

    # Measurement words to strip from ingredient names
    MEASUREMENTS = {
        "cup",
        "cups",
        "tbsp",
        "tablespoon",
        "tablespoons",
        "tsp",
        "teaspoon",
        "teaspoons",
        "oz",
        "ounce",
        "ounces",
        "lb",
        "lbs",
        "pound",
        "pounds",
        "g",
        "gram",
        "grams",
        "kg",
        "kilogram",
        "ml",
        "liter",
        "liters",
        "l",
        "pinch",
        "dash",
        "handful",
        "slice",
        "slices",
        "piece",
        "pieces",
        "clove",
        "cloves",
        "sprig",
        "sprigs",
        "bunch",
        "bunches",
        "can",
        "cans",
        "jar",
        "jars",
        "package",
        "packages",
    }

    def __init__(self, ingredients_path: str = "src/data/ingredients.json"):
        self.ingredients_data = {}
        self._load_ingredients(ingredients_path)

    def _load_ingredients(self, path: str):
        """Load ingredient price data from JSON file."""
        try:
            with open(path, "r") as f:
                data = json.load(f)
                self.ingredients_data = data.get("ingredients", {})
        except FileNotFoundError:
            self.ingredients_data = {}

    def _clean_ingredient_name(self, ingredient: str) -> str:
        """
        Clean ingredient name by removing quantities and measurements.
        e.g., "1.5 Cups Vegetable Broth" -> "vegetable broth"
        """
        # Lowercase and strip
        cleaned = ingredient.lower().strip()

        # Remove numbers (including fractions like 1/2, decimals like 1.5)
        cleaned = re.sub(r"[\d./]+", "", cleaned)

        # Remove measurement words
        words = cleaned.split()
        words = [w for w in words if w not in self.MEASUREMENTS]

        # Rejoin and clean up extra spaces
        cleaned = " ".join(words).strip()

        return cleaned

    def get_ingredient_cost(self, ingredient: str, grams: float = None) -> dict:
        """
        Get cost for an ingredient.

        Args:
            ingredient: Ingredient name
            grams: Amount in grams (uses typical serving if not provided)

        Returns:
            Dict with price_per_gram, amount_grams, cost, category
        """
        ingredient_lower = ingredient.lower().strip()
        cleaned_ingredient = self._clean_ingredient_name(ingredient)

        # Try direct match first (with original)
        if ingredient_lower in self.ingredients_data:
            data = self.ingredients_data[ingredient_lower]
        # Try direct match with cleaned name
        elif cleaned_ingredient in self.ingredients_data:
            data = self.ingredients_data[cleaned_ingredient]
        else:
            # Try partial matching with cleaned name - prefer shorter/exact matches
            data = None
            best_match = None
            best_score = float("inf")

            for key in self.ingredients_data:
                # Check if there's a match
                if cleaned_ingredient == key:
                    # Exact match - use immediately
                    best_match = key
                    break
                elif key in cleaned_ingredient:
                    # Key is substring of ingredient (e.g., "thyme" in "dried thyme")
                    # Prefer longer keys (more specific)
                    score = len(cleaned_ingredient) - len(key)
                    if score < best_score:
                        best_score = score
                        best_match = key
                elif cleaned_ingredient in key:
                    # Ingredient is substring of key (e.g., "pepper" in "bell pepper")
                    # Penalize this - we want to avoid "pepper" matching "bell pepper"
                    score = len(key) - len(cleaned_ingredient) + 100  # Add penalty
                    if score < best_score:
                        best_score = score
                        best_match = key

            if best_match:
                data = self.ingredients_data[best_match]

            # If still not found, try matching individual words
            if data is None:
                cleaned_words = cleaned_ingredient.split()
                for key in self.ingredients_data:
                    # Check if any significant word matches exactly
                    if any(word == key for word in cleaned_words if len(word) > 2):
                        data = self.ingredients_data[key]
                        break
                    # Check if key matches any word
                    if any(key == word for word in cleaned_words if len(word) > 2):
                        data = self.ingredients_data[key]
                        break

            if data is None:
                # Not found - return estimate with lower defaults
                return {
                    "ingredient": ingredient,
                    "price_per_gram": 0.005,  # Default estimate (€5/kg)
                    "amount_grams": grams or 50,  # Lower default portion
                    "cost": (grams or 50) * 0.005,
                    "category": "unknown",
                    "estimated": True,
                }

        amount = grams or data.get("typical_serving_grams", 100)
        price_per_gram = data.get("price_per_gram", 0.01)

        return {
            "ingredient": ingredient,
            "price_per_gram": price_per_gram,
            "amount_grams": amount,
            "cost": round(amount * price_per_gram, 2),
            "category": data.get("category", "unknown"),
            "estimated": False,
        }

    def calculate_recipe_cost(self, ingredients: list, servings: int = 1) -> dict:
        """
        Calculate total cost for a recipe based on ingredients.

        Args:
            ingredients: List of ingredient names
            servings: Number of servings (scales the cost)

        Returns:
            Dict with total_cost, cost_per_serving, ingredient_breakdown
        """
        breakdown = []
        total_cost = 0.0

        for ingredient in ingredients:
            cost_data = self.get_ingredient_cost(ingredient)
            breakdown.append(cost_data)
            total_cost += cost_data["cost"]

        return {
            "total_cost": round(total_cost, 2),
            "cost_per_serving": round(total_cost / servings, 2) if servings > 0 else total_cost,
            "ingredient_count": len(ingredients),
            "breakdown": breakdown,
        }


class NutritionTools:
    def evaluate(
        self,
        recipe: dict,
        target_calories: int = 2000,
        protein_min: int = 50,
        carbs_max: int = None,
        fat_max: int = None,
    ) -> dict:
        """
        Evaluate recipe nutrition against user profile targets.

        Args:
            recipe: Recipe dict with calories, protein, carbs, fat
            target_calories: Daily calorie target
            protein_min: Minimum daily protein target
            carbs_max: Maximum daily carbs (optional)
            fat_max: Maximum daily fat (optional)
        """
        calories = recipe.get("calories", 0)
        protein = recipe.get("protein", 0)
        carbs = recipe.get("carbs", 0)
        fat = recipe.get("fat", 0)

        # Calorie score: optimal range is 400-700 per meal
        if 400 <= calories <= 700:
            cal_score = 1.0
        elif calories < 400:
            cal_score = max(0.3, calories / 400)
        else:
            cal_score = max(0.3, 1.0 - (calories - 700) / 500)

        # Protein score: 40g per meal is optimal (higher is better up to target)
        protein_target = max(protein_min / 3, 20)  # At least 20g per meal
        protein_score = min(protein / protein_target, 1.0) if protein_target > 0 else 1.0

        # Carbs penalty if over max (for low-carb profiles)
        carbs_score = 1.0
        if carbs_max:
            meal_carbs_max = carbs_max / 3
            if carbs > meal_carbs_max:
                carbs_score = max(0.3, 1.0 - (carbs - meal_carbs_max) / meal_carbs_max)

        # Fat penalty if over max
        fat_score = 1.0
        if fat_max:
            meal_fat_max = fat_max / 3
            if fat > meal_fat_max:
                fat_score = max(0.3, 1.0 - (fat - meal_fat_max) / meal_fat_max)

        # Weighted average (heavier on calories and protein)
        score = cal_score * 0.35 + protein_score * 0.35 + carbs_score * 0.15 + fat_score * 0.15

        reason = f"Cal: {calories} (target ~{target_calories//3}), Protein: {protein}g"
        return {"score": round(score, 2), "reason": reason}


class BudgetTools:
    def __init__(self, ingredients_path: str = "src/data/ingredients.json"):
        self.price_calculator = IngredientPriceCalculator(ingredients_path)

    def calculate_recipe_cost(self, recipe: dict) -> dict:
        """
        Calculate detailed cost for a recipe using ingredients.json.

        Args:
            recipe: Recipe dict with ingredients list

        Returns:
            Dict with total_cost, cost_per_serving, breakdown
        """
        ingredients = recipe.get("ingredients", [])
        if isinstance(ingredients, str):
            ingredients = [i.strip() for i in ingredients.split(",")]

        return self.price_calculator.calculate_recipe_cost(ingredients)

    def evaluate(
        self,
        recipe: dict,
        weekly_budget: float = 50.0,
        household_size: int = 1,
        meals_per_day: int = 3,
    ) -> dict:
        """
        Evaluate recipe cost against user budget.

        Args:
            recipe: Recipe dict with cost or ingredients
            weekly_budget: Weekly budget in euros
            household_size: Number of people to feed
            meals_per_day: Number of meals per day
        """
        # Try to calculate cost from ingredients if available
        ingredients = recipe.get("ingredients", [])
        if ingredients and isinstance(ingredients, (list, str)):
            cost_data = self.calculate_recipe_cost(recipe)
            cost = cost_data.get("total_cost", recipe.get("cost", 0))
        else:
            cost = recipe.get("cost", 0)

        # Calculate daily budget (simpler model that works well for scoring)
        daily_budget = weekly_budget / 7 if weekly_budget > 0 else 0

        # Cost scales with household size
        scaled_cost = cost * household_size

        # Score based on daily budget (allows for varied meal costs within a day)
        if daily_budget > 0:
            # A meal costing 0 gets perfect score
            # Score decreases as cost approaches daily budget
            ratio = scaled_cost / daily_budget
            if ratio <= 0.33:  # Under 1/3 of daily budget = excellent
                score = 1.0
            elif ratio <= 0.5:  # Under half = good
                score = 0.9
            elif ratio <= 0.75:  # Under 3/4 = acceptable
                score = 0.7
            elif ratio <= 1.0:  # Under full daily budget = okay
                score = 0.5
            else:  # Over daily budget = poor
                score = max(0.1, 0.5 - (ratio - 1.0) * 0.3)
        else:
            score = 0.5

        return {
            "score": round(min(score, 1.0), 2),
            "cost": cost,
            "scaled_cost": round(scaled_cost, 2),
            "reason": f"€{cost}/meal (€{scaled_cost} for {household_size} people)",
        }


class RecipeTools:
    def filter_by_restrictions(
        self,
        meals: list,
        dietary_restrictions: list = None,
        allergies: list = None,
        max_prep_time: int = None,
    ) -> list:
        """
        Filter meals by dietary restrictions and constraints.

        Args:
            meals: List of recipe dicts
            dietary_restrictions: List like ["vegetarian", "low-carb"]
            allergies: List of allergens to avoid
            max_prep_time: Maximum prep time in minutes
        """
        filtered = meals

        if dietary_restrictions:
            for restriction in dietary_restrictions:
                restriction = restriction.lower()
                if restriction == "vegetarian":
                    # Filter out meat-containing recipes by checking tags
                    filtered = [
                        m
                        for m in filtered
                        if "vegetarian" in m.get("tags", "").lower()
                        or not any(
                            meat in m.get("ingredients", [])
                            for meat in [
                                "beef",
                                "chicken",
                                "pork",
                                "fish",
                                "salmon",
                                "tuna",
                                "shrimp",
                                "ground beef",
                                "chicken breast",
                                "chicken thigh",
                            ]
                        )
                    ]
                elif restriction == "low-carb":
                    filtered = [m for m in filtered if m.get("carbs", 100) <= 50]
                elif restriction == "high-protein":
                    filtered = [m for m in filtered if m.get("protein", 0) >= 25]

        if allergies:
            for allergen in allergies:
                allergen = allergen.lower()
                filtered = [
                    m for m in filtered if allergen not in str(m.get("ingredients", [])).lower()
                ]

        if max_prep_time:
            filtered = [m for m in filtered if m.get("prep_time", 0) <= max_prep_time]

        return filtered

    def select(
        self,
        meals: list,
        preferences: str = "",
        dietary_restrictions: list = None,
        max_prep_time: int = None,
        count: int = 21,
    ) -> list:
        """
        Select meals based on preferences and constraints, ensuring variety across meal types.

        Args:
            meals: List of recipe dicts
            preferences: Preference string (e.g., "healthy quick")
            dietary_restrictions: List of dietary restrictions
            max_prep_time: Maximum prep time in minutes
            count: Number of meals to select (default 21 for a week: 7 breakfast + 7 lunch + 7 dinner)
        """
        # First filter by restrictions
        filtered = self.filter_by_restrictions(
            meals, dietary_restrictions=dietary_restrictions, max_prep_time=max_prep_time
        )

        # Group by meal type
        by_type = {"breakfast": [], "lunch": [], "dinner": []}
        for meal in filtered:
            meal_type = meal.get("meal_type", "dinner")
            by_type[meal_type].append(meal)

        # If preferences given, sort each group by preference match
        if preferences:
            pref_words = preferences.lower().split()

            def match_score(meal):
                tags = meal.get("tags", "").lower()
                return sum(1 for word in pref_words if word in tags)

            for meal_type in by_type:
                by_type[meal_type] = sorted(by_type[meal_type], key=match_score, reverse=True)

        # Select balanced meals: 7 from each type for a week
        selected = []
        meals_per_type = max(7, count // 3)

        for meal_type in ["breakfast", "lunch", "dinner"]:
            available = by_type[meal_type]
            # Take up to meals_per_type, but ensure variety
            to_add = available[:meals_per_type] if len(available) >= meals_per_type else available
            selected.extend(to_add)

        return selected[:count] if len(selected) >= count else selected


class ScheduleTools:
    def __init__(self, ingredients_path: str = "src/data/ingredients.json"):
        self.price_calculator = IngredientPriceCalculator(ingredients_path)

    def build(self, selected_meals: list, household_size: int = 1, meals_per_day: int = 3) -> dict:
        """
        Build weekly meal schedule and shopping list with variety.

        Args:
            selected_meals: List of selected meal names or dicts
            household_size: Number of people (for shopping quantities)
            meals_per_day: Number of meals per day
        """
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        meal_slots = ["breakfast", "lunch", "dinner"][:meals_per_day]

        # Group meals by type for proper scheduling
        meals_by_type = {"breakfast": [], "lunch": [], "dinner": []}
        for meal in selected_meals:
            if isinstance(meal, dict):
                meal_type = meal.get("meal_type", "dinner")
                meals_by_type[meal_type].append(meal)
            else:
                meals_by_type["dinner"].append({"name": meal})

        # If no meals for a type, use dinner meals as fallback
        for slot in meal_slots:
            if not meals_by_type[slot]:
                meals_by_type[slot] = (
                    meals_by_type["dinner"][:] if meals_by_type["dinner"] else selected_meals[:]
                )

        weekly_plan = {}
        used_meals = {"breakfast": set(), "lunch": set(), "dinner": set()}
        all_assigned_meals = []

        for day in days:
            weekly_plan[day] = {}
            for slot in meal_slots:
                available = meals_by_type.get(slot, [])
                if available:
                    # Try to pick a meal not used recently for variety
                    meal = self._pick_varied_meal(available, used_meals[slot])
                    if isinstance(meal, dict):
                        weekly_plan[day][slot] = meal
                        meal_name = meal.get("name", "")
                        used_meals[slot].add(meal_name)
                        # Reset used meals if we've used them all (for longer weeks)
                        if len(used_meals[slot]) >= len(available):
                            used_meals[slot] = set()
                    else:
                        weekly_plan[day][slot] = {"name": meal}
                    all_assigned_meals.append(meal)
                else:
                    weekly_plan[day][slot] = {"name": "No meal assigned"}

        # Build shopping list from all assigned meals
        shopping_list, total_cost = self._build_shopping_list(all_assigned_meals, household_size)

        return {
            "weekly_plan": weekly_plan,
            "shopping_list": shopping_list,
            "shopping_total": round(total_cost, 2),
        }

    def _pick_varied_meal(self, meals: list, used: set) -> dict:
        """Pick a meal with preference for variety (not recently used)."""
        import random

        # First try to find unused meals
        unused = [m for m in meals if m.get("name", "") not in used]
        if unused:
            return random.choice(unused)

        # If all used, just pick randomly
        return random.choice(meals) if meals else {"name": "No meal"}

    def _build_shopping_list(self, meals: list, household_size: int = 1) -> tuple:
        """Aggregate ingredients from meals into shopping list with portion-based pricing."""
        ingredient_counts = {}

        for meal in meals:
            if isinstance(meal, dict):
                ingredients = meal.get("ingredients", [])
                if isinstance(ingredients, str):
                    ingredients = [i.strip() for i in ingredients.split(",")]
                for ing in ingredients:
                    ing_lower = ing.lower()
                    ingredient_counts[ing_lower] = ingredient_counts.get(ing_lower, 0) + 1

        shopping_list = []
        total_cost = 0.0

        for item, count in sorted(ingredient_counts.items()):
            # Get price info with portion details
            price_info = self.price_calculator.get_ingredient_cost(item)

            # Portion size (grams per single recipe use)
            portion_grams = price_info.get("amount_grams", 100)
            price_per_gram = price_info.get("price_per_gram", 0.01)

            # Calculate costs
            cost_per_portion = round(portion_grams * price_per_gram, 2)
            total_portions = count * household_size
            total_grams = portion_grams * total_portions
            item_total = cost_per_portion * total_portions

            shopping_list.append(
                {
                    "item": item.title(),
                    "quantity": f"{total_portions}x",
                    "portion_grams": portion_grams,
                    "total_grams": round(total_grams, 0),
                    "cost_per_portion": cost_per_portion,
                    "total_price": round(item_total, 2),
                    "price_per_kg": round(price_per_gram * 1000, 2),
                    "category": price_info.get("category", "other"),
                    "estimated": price_info.get("estimated", False),
                }
            )
            total_cost += item_total

        if not shopping_list:
            shopping_list = [
                {
                    "item": "See recipe ingredients",
                    "quantity": "as needed",
                    "portion_grams": 0,
                    "total_grams": 0,
                    "cost_per_portion": 0,
                    "total_price": 0,
                    "category": "other",
                }
            ]

        return shopping_list, total_cost
