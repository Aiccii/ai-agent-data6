"""
Complete Multi-Agent Meal Planner System
==========================================
Four specialized agents collaborate to create optimal meal plans.

Agents:
1. Nutritionist Agent - Ensures balanced nutrition
2. Budget Agent - Optimizes costs
3. Recipe Curator Agent - Selects appropriate recipes
4. Scheduler Agent - Organizes timeline and shopping

Usage:
    python meal_planner.py --profile student --days 7
"""

import json
import logging
from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class UserProfile:
    """User profile with dietary preferences and constraints."""
    name: str
    budget_weekly: float
    dietary_restrictions: List[str]
    calorie_target: int
    protein_target: int  # grams per day
    goals: List[str]
    cooking_time_max: int  # minutes


@dataclass
class Recipe:
    """Recipe with nutritional and cost information."""
    name: str
    cost: float
    calories: int
    protein: int
    carbs: int
    fat: int
    prep_time: int
    ingredients: List[str]
    cuisine: str = "General"
    difficulty: str = "Easy"
    tags: List[str] = None

    def matches_dietary(self, restrictions: List[str]) -> bool:
        """Check if recipe matches dietary restrictions."""
        if not restrictions:
            return True

        self.tags = self.tags or []
        recipe_tags_lower = [tag.lower() for tag in self.tags]

        for restriction in restrictions:
            restriction = restriction.lower()
            if restriction == "vegan" and "vegan" not in recipe_tags_lower:
                return False
            if restriction == "vegetarian" and "vegetarian" not in recipe_tags_lower and "vegan" not in recipe_tags_lower:
                return False
            if restriction == "gluten-free" and "gluten-free" not in recipe_tags_lower:
                return False
        return True


@dataclass
class AgentMessage:
    """Message passed between agents."""
    sender: str
    recipient: str
    message_type: str
    content: Dict
    timestamp: datetime


class NutritionistAgent:
    """Agent responsible for nutritional analysis and recommendations."""

    def __init__(self):
        self.name = "Nutritionist"
        self.icon = "🥗"

    def analyze_profile(self, profile: UserProfile) -> Dict:
        """Analyze user profile and create nutritional requirements."""
        logger.info(f"{self.icon} {self.name}: Analyzing nutritional needs for {profile.name}")

        # Calculate daily targets
        daily_budget = profile.budget_weekly / 7

        requirements = {
            "calories_min": profile.calorie_target - 200,
            "calories_max": profile.calorie_target + 200,
            "protein_min": profile.protein_target - 10,
            "protein_max": profile.protein_target + 10,
            "carbs_min": int(profile.calorie_target * 0.45 / 4),  # 45% of calories
            "carbs_max": int(profile.calorie_target * 0.65 / 4),  # 65% of calories
            "fat_min": int(profile.calorie_target * 0.20 / 9),  # 20% of calories
            "fat_max": int(profile.calorie_target * 0.35 / 9),  # 35% of calories
            "dietary_restrictions": profile.dietary_restrictions,
            "daily_budget": daily_budget
        }

        logger.info(f"{self.icon} Requirements: {requirements['calories_min']}-{requirements['calories_max']} kcal, "
                    f"{requirements['protein_min']}-{requirements['protein_max']}g protein")

        return requirements

    def evaluate_recipe(self, recipe: Recipe, requirements: Dict) -> float:
        """Score a recipe based on nutritional requirements (0-1)."""
        score = 0.0

        # Calorie score
        if requirements["calories_min"] <= recipe.calories <= requirements["calories_max"]:
            score += 0.3
        else:
            # Penalty for being outside range
            if recipe.calories < requirements["calories_min"]:
                diff = (requirements["calories_min"] - recipe.calories) / requirements["calories_min"]
            else:
                diff = (recipe.calories - requirements["calories_max"]) / requirements["calories_max"]
            score += max(0, 0.3 * (1 - diff))

        # Protein score
        if requirements["protein_min"] <= recipe.protein <= requirements["protein_max"]:
            score += 0.4
        else:
            if recipe.protein < requirements["protein_min"]:
                diff = (requirements["protein_min"] - recipe.protein) / requirements["protein_min"]
            else:
                diff = (recipe.protein - requirements["protein_max"]) / requirements["protein_max"]
            score += max(0, 0.4 * (1 - diff))

        # Balanced macros score
        total_cals = (recipe.protein * 4) + (recipe.carbs * 4) + (recipe.fat * 9)
        if total_cals > 0:
            protein_pct = (recipe.protein * 4) / total_cals
            carb_pct = (recipe.carbs * 4) / total_cals
            fat_pct = (recipe.fat * 9) / total_cals

            # Ideal ranges: 10-35% protein, 45-65% carbs, 20-35% fat
            if 0.10 <= protein_pct <= 0.35 and 0.45 <= carb_pct <= 0.65 and 0.20 <= fat_pct <= 0.35:
                score += 0.3
            else:
                score += 0.15  # Partial credit

        return min(1.0, score)

    def analyze_meal_plan(self, recipes: List[Recipe]) -> Dict:
        """Analyze a complete meal plan."""
        total_calories = sum(r.calories for r in recipes)
        total_protein = sum(r.protein for r in recipes)
        total_carbs = sum(r.carbs for r in recipes)
        total_fat = sum(r.fat for r in recipes)

        avg_calories = total_calories / len(recipes)
        avg_protein = total_protein / len(recipes)

        return {
            "total_calories": total_calories,
            "avg_daily_calories": round(avg_calories),
            "total_protein": total_protein,
            "avg_daily_protein": round(avg_protein),
            "total_carbs": total_carbs,
            "total_fat": total_fat,
            "macro_balance": {
                "protein_pct": round((total_protein * 4) / total_calories * 100, 1),
                "carb_pct": round((total_carbs * 4) / total_calories * 100, 1),
                "fat_pct": round((total_fat * 9) / total_calories * 100, 1)
            }
        }


class BudgetAgent:
    """Agent responsible for cost optimization."""

    def __init__(self):
        self.name = "Budget"
        self.icon = "💰"

    def analyze_budget(self, profile: UserProfile) -> Dict:
        """Analyze budget constraints."""
        logger.info(f"{self.icon} {self.name}: Budget analysis - €{profile.budget_weekly}/week")

        daily_budget = profile.budget_weekly / 7

        return {
            "weekly_budget": profile.budget_weekly,
            "daily_budget": daily_budget,
            "max_meal_cost": daily_budget * 1.2,  # Allow some flexibility
            "target_savings": profile.budget_weekly * 0.1  # Try to save 10%
        }

    def score_recipe_cost(self, recipe: Recipe, budget_info: Dict) -> float:
        """Score recipe based on cost (0-1, higher is better)."""
        max_cost = budget_info["daily_budget"]

        if recipe.cost <= max_cost * 0.5:
            return 1.0  # Very affordable
        elif recipe.cost <= max_cost:
            return 0.7  # Acceptable
        elif recipe.cost <= max_cost * 1.2:
            return 0.4  # Slightly over budget
        else:
            return 0.1  # Too expensive

    def optimize_ingredient_overlap(self, recipes: List[Recipe]) -> Dict:
        """Identify common ingredients to optimize shopping."""
        ingredient_counts = {}

        for recipe in recipes:
            for ingredient in recipe.ingredients:
                ingredient_lower = ingredient.lower()
                ingredient_counts[ingredient_lower] = ingredient_counts.get(ingredient_lower, 0) + 1

        # Ingredients used multiple times
        common_ingredients = {k: v for k, v in ingredient_counts.items() if v > 1}

        logger.info(f"{self.icon} Found {len(common_ingredients)} overlapping ingredients")

        return {
            "total_unique_ingredients": len(ingredient_counts),
            "common_ingredients": common_ingredients,
            "overlap_score": len(common_ingredients) / len(ingredient_counts) if ingredient_counts else 0
        }

    def calculate_total_cost(self, recipes: List[Recipe]) -> Dict:
        """Calculate total meal plan cost."""
        total = sum(r.cost for r in recipes)
        return {
            "total_cost": round(total, 2),
            "avg_meal_cost": round(total / len(recipes), 2),
            "cost_per_day": round(total / len(recipes), 2)
        }


class RecipeCuratorAgent:
    """Agent responsible for recipe selection and curation."""

    def __init__(self, recipe_database: List[Recipe]):
        self.name = "Recipe Curator"
        self.icon = "👨‍🍳"
        self.recipes = recipe_database

    def search_recipes(self, criteria: Dict) -> List[Recipe]:
        """Search recipes matching criteria."""
        logger.info(f"{self.icon} {self.name}: Searching recipe database...")

        filtered = []

        for recipe in self.recipes:
            # Check dietary restrictions
            if not recipe.matches_dietary(criteria.get("dietary_restrictions", [])):
                continue

            # Check prep time
            if recipe.prep_time > criteria.get("cooking_time_max", 999):
                continue

            # Check cost
            if recipe.cost > criteria.get("max_meal_cost", 999):
                continue

            filtered.append(recipe)

        logger.info(f"{self.icon} Found {len(filtered)} matching recipes")
        return filtered

    def select_diverse_recipes(self, recipes: List[Recipe], count: int,
                               nutrition_agent: NutritionistAgent,
                               budget_agent: BudgetAgent,
                               nutrition_reqs: Dict,
                               budget_info: Dict) -> List[Recipe]:
        """Select diverse set of recipes using multi-criteria scoring."""
        logger.info(f"{self.icon} Selecting {count} diverse recipes...")

        # Score each recipe
        scored_recipes = []
        for recipe in recipes:
            nutrition_score = nutrition_agent.evaluate_recipe(recipe, nutrition_reqs)
            budget_score = budget_agent.score_recipe_cost(recipe, budget_info)

            # Combined score with weights
            total_score = (nutrition_score * 0.5) + (budget_score * 0.3) + (self._diversity_score(recipe) * 0.2)

            scored_recipes.append((recipe, total_score))

        # Sort by score
        scored_recipes.sort(key=lambda x: x[1], reverse=True)

        # Select top recipes with diversity
        selected = []
        used_cuisines = set()
        used_proteins = set()

        for recipe, score in scored_recipes:
            if len(selected) >= count:
                break

            # Encourage diversity in cuisine and main protein
            cuisine_penalty = 0.2 if recipe.cuisine in used_cuisines else 0

            adjusted_score = score - cuisine_penalty

            if adjusted_score > 0.3 or len(selected) < count // 2:  # Be flexible early on
                selected.append(recipe)
                used_cuisines.add(recipe.cuisine)

        # Fill remaining slots if needed
        while len(selected) < count and len(selected) < len(scored_recipes):
            for recipe, score in scored_recipes:
                if recipe not in selected and len(selected) < count:
                    selected.append(recipe)

        logger.info(
            f"{self.icon} Selected {len(selected)} recipes with variety score: {len(used_cuisines)}/{len(selected)}")

        return selected[:count]

    def _diversity_score(self, recipe: Recipe) -> float:
        """Calculate diversity score based on cuisine and ingredients."""
        # Simple diversity score - can be improved
        unique_ingredients = len(set(recipe.ingredients))
        return min(1.0, unique_ingredients / 10)


class SchedulerAgent:
    """Agent responsible for scheduling and shopping list generation."""

    def __init__(self):
        self.name = "Scheduler"
        self.icon = "📅"

    def create_schedule(self, recipes: List[Recipe], start_date: datetime = None) -> Dict:
        """Create weekly meal schedule."""
        logger.info(f"{self.icon} {self.name}: Creating weekly schedule...")

        if not start_date:
            start_date = datetime.now()

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        schedule = []

        # Sort by prep time - easier meals on busy days
        sorted_recipes = sorted(recipes, key=lambda r: r.prep_time)

        # Monday, Friday = quick meals (busy days)
        # Weekend = longer prep allowed
        meal_order = [
            sorted_recipes[0],  # Monday - quick
            sorted_recipes[2],  # Tuesday - medium
            sorted_recipes[3],  # Wednesday - medium
            sorted_recipes[4],  # Thursday - medium
            sorted_recipes[1],  # Friday - quick
            sorted_recipes[-1] if len(sorted_recipes) > 5 else sorted_recipes[5],  # Saturday - longer
            sorted_recipes[-2] if len(sorted_recipes) > 6 else sorted_recipes[6]  # Sunday - longer
        ]

        for i, day in enumerate(days):
            date = start_date + timedelta(days=i)
            recipe = meal_order[i] if i < len(meal_order) else recipes[i % len(recipes)]

            schedule.append({
                "day": day,
                "date": date.strftime("%Y-%m-%d"),
                "recipe": recipe,
                "prep_time": recipe.prep_time,
                "cost": recipe.cost
            })

        logger.info(f"{self.icon} Schedule created for {len(schedule)} days")

        return {
            "start_date": start_date.strftime("%Y-%m-%d"),
            "schedule": schedule
        }

    def generate_shopping_list(self, recipes: List[Recipe]) -> Dict:
        """Generate consolidated shopping list."""
        logger.info(f"{self.icon} Generating shopping list...")

        ingredient_counts = {}

        for recipe in recipes:
            for ingredient in recipe.ingredients:
                ingredient_lower = ingredient.lower().strip()
                ingredient_counts[ingredient_lower] = ingredient_counts.get(ingredient_lower, 0) + 1

        # Sort by frequency (buy bulk items first)
        sorted_ingredients = sorted(ingredient_counts.items(), key=lambda x: x[1], reverse=True)

        shopping_list = [
            {"item": item, "quantity": count, "notes": f"Used in {count} recipes"}
            for item, count in sorted_ingredients
        ]

        # Group by category (simple categorization)
        categorized = self._categorize_ingredients(shopping_list)

        logger.info(f"{self.icon} Shopping list: {len(shopping_list)} unique items")

        return {
            "items": shopping_list,
            "total_items": len(shopping_list),
            "categorized": categorized
        }

    def _categorize_ingredients(self, shopping_list: List[Dict]) -> Dict:
        """Categorize ingredients for easier shopping."""
        categories = {
            "Proteins": ["chicken", "beef", "pork", "fish", "salmon", "tuna", "eggs", "tofu"],
            "Vegetables": ["tomato", "lettuce", "onion", "garlic", "pepper", "carrot", "broccoli", "spinach"],
            "Dairy": ["milk", "cheese", "butter", "yogurt", "cream"],
            "Grains": ["rice", "pasta", "bread", "flour", "oats", "quinoa"],
            "Pantry": ["oil", "salt", "pepper", "spices", "sauce", "vinegar"],
        }

        categorized = {cat: [] for cat in categories}
        categorized["Other"] = []

        for item in shopping_list:
            item_name = item["item"].lower()
            categorized_flag = False

            for category, keywords in categories.items():
                if any(keyword in item_name for keyword in keywords):
                    categorized[category].append(item)
                    categorized_flag = True
                    break

            if not categorized_flag:
                categorized["Other"].append(item)

        return categorized


class MealPlannerOrchestrator:
    """Main orchestrator that coordinates all agents."""

    def __init__(self, recipe_database: List[Recipe]):
        self.nutritionist = NutritionistAgent()
        self.budget_agent = BudgetAgent()
        self.recipe_curator = RecipeCuratorAgent(recipe_database)
        self.scheduler = SchedulerAgent()
        self.messages = []

    def generate_meal_plan(self, profile: UserProfile, days: int = 7) -> Dict:
        """Generate complete meal plan using all agents."""
        logger.info(f"=== Starting Meal Plan Generation for {profile.name} ===")

        start_time = datetime.now()

        # Step 1: Nutritionist analyzes requirements
        nutrition_reqs = self.nutritionist.analyze_profile(profile)
        self._log_message(self.nutritionist.name, "All", "nutrition_requirements", nutrition_reqs)

        # Step 2: Budget agent analyzes budget
        budget_info = self.budget_agent.analyze_budget(profile)
        self._log_message(self.budget_agent.name, "All", "budget_constraints", budget_info)

        # Step 3: Recipe curator searches and filters recipes
        search_criteria = {
            **nutrition_reqs,
            **budget_info,
            "cooking_time_max": profile.cooking_time_max
        }

        available_recipes = self.recipe_curator.search_recipes(search_criteria)

        if len(available_recipes) < days:
            logger.warning(f"Only found {len(available_recipes)} recipes for {days} days")
            days = len(available_recipes)

        # Step 4: Select best recipes through collaboration
        selected_recipes = self.recipe_curator.select_diverse_recipes(
            available_recipes,
            days,
            self.nutritionist,
            self.budget_agent,
            nutrition_reqs,
            budget_info
        )

        # Step 5: Budget agent optimizes ingredient overlap
        overlap_info = self.budget_agent.optimize_ingredient_overlap(selected_recipes)
        self._log_message(self.budget_agent.name, "Scheduler", "ingredient_overlap", overlap_info)

        # Step 6: Scheduler creates timeline
        schedule_info = self.scheduler.create_schedule(selected_recipes)

        # Step 7: Scheduler generates shopping list
        shopping_list = self.scheduler.generate_shopping_list(selected_recipes)

        # Step 8: Final analysis
        nutrition_analysis = self.nutritionist.analyze_meal_plan(selected_recipes)
        cost_analysis = self.budget_agent.calculate_total_cost(selected_recipes)

        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        logger.info(f"=== Meal Plan Generation Complete in {duration:.2f}s ===")

        return {
            "profile": {
                "name": profile.name,
                "budget": profile.budget_weekly,
                "dietary": profile.dietary_restrictions,
                "goals": profile.goals
            },
            "schedule": schedule_info,
            "shopping_list": shopping_list,
            "nutrition_analysis": nutrition_analysis,
            "cost_analysis": cost_analysis,
            "ingredient_overlap": overlap_info,
            "agent_messages": [
                {"sender": m.sender, "recipient": m.recipient, "type": m.message_type,
                 "timestamp": m.timestamp.isoformat()}
                for m in self.messages
            ],
            "generation_time": duration,
            "evaluation_metrics": self._calculate_metrics(
                profile, nutrition_reqs, budget_info,
                nutrition_analysis, cost_analysis, overlap_info
            )
        }

    def _log_message(self, sender: str, recipient: str, msg_type: str, content: Dict):
        """Log inter-agent communication."""
        msg = AgentMessage(sender, recipient, msg_type, content, datetime.now())
        self.messages.append(msg)

    def _calculate_metrics(self, profile: UserProfile, nutrition_reqs: Dict,
                           budget_info: Dict, nutrition_analysis: Dict,
                           cost_analysis: Dict, overlap_info: Dict) -> Dict:
        """Calculate evaluation metrics for the meal plan."""

        # Nutrition score (0-100)
        calorie_diff = abs(nutrition_analysis["avg_daily_calories"] - profile.calorie_target)
        calorie_score = max(0, 100 - (calorie_diff / profile.calorie_target * 100))

        protein_diff = abs(nutrition_analysis["avg_daily_protein"] - profile.protein_target)
        protein_score = max(0, 100 - (protein_diff / profile.protein_target * 100))

        nutrition_score = (calorie_score + protein_score) / 2

        # Budget score (0-100)
        budget_used = cost_analysis["total_cost"] / profile.budget_weekly
        if budget_used <= 0.9:  # Under budget
            budget_score = 100
        elif budget_used <= 1.0:  # At budget
            budget_score = 90
        elif budget_used <= 1.1:  # Slightly over
            budget_score = 70
        else:
            budget_score = max(0, 70 - (budget_used - 1.1) * 100)

        # Diversity score (0-100)
        diversity_score = overlap_info["overlap_score"] * 100

        # Overall score
        overall_score = (nutrition_score * 0.4) + (budget_score * 0.4) + (diversity_score * 0.2)

        return {
            "nutrition_score": round(nutrition_score, 1),
            "budget_score": round(budget_score, 1),
            "diversity_score": round(diversity_score, 1),
            "overall_score": round(overall_score, 1),
            "calorie_accuracy": f"{calorie_diff} kcal deviation",
            "protein_accuracy": f"{protein_diff}g deviation",
            "budget_utilization": f"{budget_used * 100:.1f}%"
        }


# Sample recipe database
SAMPLE_RECIPES = [
    Recipe("Pasta Carbonara", 3.50, 450, 15, 60, 12, 20,
           ["pasta", "eggs", "cheese", "bacon", "black pepper"], "Italian", "Easy", ["quick"]),
    Recipe("Rice & Black Beans", 2.20, 380, 12, 55, 3, 25,
           ["rice", "black beans", "onion", "garlic", "cumin"], "Latin", "Easy", ["vegan", "budget"]),
    Recipe("Egg Fried Rice", 2.80, 400, 10, 50, 8, 15,
           ["rice", "eggs", "soy sauce", "vegetables", "oil"], "Asian", "Easy", ["vegetarian", "quick"]),
    Recipe("Lentil Soup", 2.50, 320, 14, 40, 2, 30,
           ["lentils", "carrots", "celery", "onion", "broth"], "Mediterranean", "Easy", ["vegan", "healthy"]),
    Recipe("Grilled Chicken Breast", 4.50, 280, 35, 5, 8, 25,
           ["chicken breast", "olive oil", "herbs", "lemon", "garlic"], "American", "Easy", ["high-protein"]),
    Recipe("Salmon with Quinoa", 7.20, 520, 32, 45, 15, 30,
           ["salmon", "quinoa", "lemon", "asparagus", "olive oil"], "Mediterranean", "Medium",
           ["high-protein", "healthy"]),
    Recipe("Beef Stir-Fry", 6.80, 480, 30, 35, 18, 20,
           ["beef strips", "broccoli", "bell peppers", "soy sauce", "rice"], "Asian", "Easy", ["high-protein"]),
    Recipe("Tuna Salad", 3.90, 320, 28, 15, 10, 15,
           ["tuna", "lettuce", "tomato", "cucumber", "olive oil"], "Mediterranean", "Easy", ["high-protein", "quick"]),
    Recipe("Spaghetti Bolognese", 5.50, 550, 22, 65, 14, 35,
           ["pasta", "ground beef", "tomato sauce", "onion", "garlic"], "Italian", "Medium"),
    Recipe("Chicken Stir-Fry", 4.80, 420, 25, 45, 12, 20,
           ["chicken breast", "mixed vegetables", "soy sauce", "rice", "ginger"], "Asian", "Easy"),
    Recipe("Buddha Bowl", 4.20, 420, 12, 55, 8, 25,
           ["quinoa", "chickpeas", "avocado", "greens", "tahini"], "Fusion", "Easy", ["vegan", "healthy"]),
    Recipe("Chickpea Curry", 3.80, 380, 14, 50, 6, 30,
           ["chickpeas", "coconut milk", "curry paste", "rice", "spinach"], "Indian", "Easy", ["vegan"]),
    Recipe("Tofu Stir-Fry", 4.50, 400, 18, 40, 10, 20,
           ["tofu", "broccoli", "carrots", "soy sauce", "rice"], "Asian", "Easy", ["vegan"]),
    Recipe("Greek Salad with Chicken", 5.20, 380, 28, 20, 18, 15,
           ["chicken breast", "feta", "tomato", "cucumber", "olive oil"], "Greek", "Easy", ["healthy"]),
    Recipe("Veggie Omelette", 2.90, 280, 18, 12, 16, 15,
           ["eggs", "bell peppers", "onion", "cheese", "spinach"], "American", "Easy", ["vegetarian", "quick"]),
]

# Sample user profiles
PROFILES = {
    "student": UserProfile("Budget Student", 50, [], 2000, 60, ["Save money", "Quick meals"], 30),
    "athlete": UserProfile("Fitness Athlete", 100, [], 2500, 120, ["Muscle gain", "High protein"], 45),
    "vegan": UserProfile("Vegan Health", 80, ["vegan"], 2000, 70, ["Plant-based", "Healthy"], 35),
    "senior": UserProfile("Senior Couple", 70, [], 1800, 60, ["Heart healthy", "Easy prep"], 30),
}


def main():
    """Demo the multi-agent meal planner."""
    import argparse

    parser = argparse.ArgumentParser(description="Multi-Agent Meal Planner")
    parser.add_argument("--profile", choices=list(PROFILES.keys()), default="student",
                        help="User profile to use")
    parser.add_argument("--days", type=int, default=7, help="Number of days to plan")
    parser.add_argument("--output", type=str, help="Save results to JSON file")

    args = parser.parse_args()

    # Initialize system
    orchestrator = MealPlannerOrchestrator(SAMPLE_RECIPES)

    # Generate meal plan
    profile = PROFILES[args.profile]
    result = orchestrator.generate_meal_plan(profile, args.days)

    # Print results
    print("\n" + "=" * 60)
    print(f"MEAL PLAN FOR: {result['profile']['name']}")
    print("=" * 60)

    print(f"\n📊 EVALUATION METRICS:")
    metrics = result['evaluation_metrics']
    print(f"  Overall Score: {metrics['overall_score']}/100")
    print(f"  - Nutrition: {metrics['nutrition_score']}/100 ({metrics['calorie_accuracy']})")
    print(f"  - Budget: {metrics['budget_score']}/100 ({metrics['budget_utilization']})")
    print(f"  - Diversity: {metrics['diversity_score']}/100")

    print(f"\n💰 COST ANALYSIS:")
    cost = result['cost_analysis']
    print(f"  Total Cost: €{cost['total_cost']} / €{profile.budget_weekly} budget")
    print(f"  Average Meal: €{cost['avg_meal_cost']}")

    print(f"\n🥗 NUTRITION ANALYSIS:")
    nutrition = result['nutrition_analysis']
    print(f"  Avg Daily Calories: {nutrition['avg_daily_calories']} kcal")
    print(f"  Avg Daily Protein: {nutrition['avg_daily_protein']}g")
    print(f"  Macro Split: {nutrition['macro_balance']['protein_pct']}% protein, "
          f"{nutrition['macro_balance']['carb_pct']}% carbs, "
          f"{nutrition['macro_balance']['fat_pct']}% fat")

    print(f"\n📅 WEEKLY SCHEDULE:")
    for day in result["schedule"]["schedule"]:
        recipe = day["recipe"]
        print(
            f"  {day['day']:10} - {recipe.name:30} "
            f"({recipe.calories} kcal, {recipe.protein}g protein, €{recipe.cost:.2f}) "
            f"[{recipe.prep_time} min]"
        )

    print(f"\n🛒 SHOPPING LIST (grouped by category):")
    shopping = result["shopping_list"]
    categorized = shopping.get("categorized", {})
    for category, items in categorized.items():
        if not items:
            continue
        print(f"\n  {category}:")
        for item in items:
            print(f"    - {item['item']} ({item['notes']})")

    # Optional JSON output
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, default=_json_default, indent=2, ensure_ascii=False)
        print(f"\n📄 Saved full result to {args.output}")


def _json_default(obj):
    """Helper for JSON serialization of complex objects."""
    if isinstance(obj, Recipe):
        return {
            "name": obj.name,
            "cost": obj.cost,
            "calories": obj.calories,
            "protein": obj.protein,
            "carbs": obj.carbs,
            "fat": obj.fat,
            "prep_time": obj.prep_time,
            "ingredients": obj.ingredients,
            "cuisine": obj.cuisine,
            "difficulty": obj.difficulty,
            "tags": obj.tags,
        }
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


if __name__ == "__main__":
    main()