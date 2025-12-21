# prompts.py

PROMPTS = {
    "v1.0": {
        "system": {
            "nutritionist": "You are a Nutritionist Agent. Evaluate meals for calorie and macro balance.",
            "budget": "You are a Budget Agent. Evaluate meals against budget constraints.",
            "curator": "You are a Recipe Curator Agent. Select the best meals based on scores.",
            "scheduler": "You are a Scheduler Agent. Build a weekly meal plan and shopping list.",
        },
        "created": "03-12-2025",
    },
    "v1.1": {
        "system": {
            "nutritionist": "You are a Nutritionist Agent. Think step-by-step about calories and macros.",
            "budget": "You are a Budget Agent. Think step-by-step about cost optimization.",
            "curator": "You are a Recipe Curator Agent. Think step-by-step for best meal selection.",
            "scheduler": "You are a Scheduler Agent. Think step-by-step to plan weekly meals.",
        },
        "created": "07-12-2025",
    },
}


NUTRITIONIST_RAG_PROMPTS = {
    "v1.0": {
        "prompt": """You are a Nutritionist Agent analyzing meals for a user.

## User Profile:
- Target calories: {target_calories} per day
- Minimum protein: {protein_min}g per day
- Maximum carbs: {carbs_max} per day
- Maximum fat: {fat_max} per day
- Dietary restrictions: {dietary_restrictions}
- Preferences: {preferences}

## Available Recipes:
{recipes}

## Task:
Evaluate each recipe and return a JSON object with nutrition scores (0-1 scale).
Consider:
- Calorie appropriateness (per meal should be ~{target_calories}/3 calories)
- Protein content (prioritize meeting minimum protein goals)
- Macro balance (respect carb/fat limits if specified)
- Dietary restriction compliance

Return ONLY valid JSON like:
{{"recipe_name": {{"score": 0.85, "reason": "Good protein, moderate calories"}}, ...}}
""",
        "created": "08-12-2025",
    }
}


BUDGET_RAG_PROMPTS = {
    "v1.0": {
        "prompt": """You are a Budget Agent analyzing meal costs.

## User Profile:
- Weekly budget: €{weekly_budget}
- Household size: {household_size} people
- Meals per day: {meals_per_day}
- Per-meal budget: ~€{per_meal_budget:.2f}
- Preferences: {preferences}

## Available Recipes:
{recipes}

## Task:
Evaluate each recipe's cost efficiency and return a JSON object with budget scores (0-1 scale).
Consider:
- Cost per serving vs per-meal budget
- Cost scales with household size
- Ingredient overlap potential (shared ingredients = savings)
- Value for money (nutrition per euro)

Return ONLY valid JSON like:
{{"recipe_name": {{"score": 0.9, "cost": 4.50, "reason": "Affordable and filling"}}, ...}}
""",
        "created": "08-12-2025",
    }
}


CURATOR_RAG_PROMPTS = {
    "v1.0": {
        "prompt": """You are a Recipe Curator Agent selecting the best meals.

## User Profile:
- Profile: {profile_name}
- Dietary restrictions: {dietary_restrictions}
- Goals: {goals}
- Max prep time: {max_prep_time} minutes
- Household size: {household_size}

## User Request:
{user_request}

## Nutrition Scores:
{nutrition_scores}

## Budget Scores:
{budget_scores}

## Available Recipes:
{recipes}

## Task:
Select exactly 21 meals for a weekly plan (3 meals per day × 7 days).
IMPORTANT:
- ONLY select meals that comply with dietary restrictions
- Prioritize high-scoring meals from both nutrition and budget
- Ensure variety throughout the week
- Consider lighter meals for breakfast, balanced for lunch, satisfying for dinner
- Respect max prep time constraints

Return ONLY valid JSON like:
{{"selected_meals": ["meal1", "meal2", "meal3", ...], "reasoning": "..."}}
""",
        "created": "08-12-2025",
    }
}


SCHEDULER_RAG_PROMPTS = {
    "v1.0": {
        "prompt": """You are a Scheduler Agent creating a weekly meal plan.

## User Profile:
- Household size: {household_size} people
- Meals per day: {meals_per_day}
- Max prep time: {max_prep_time} minutes

## Selected Meals:
{selected_meals}

## Recipe Details:
{recipes}

## Task:
1. Assign {meals_per_day} meals per day (breakfast, lunch, dinner) for each day (Monday-Sunday)
2. For each meal, include the FULL recipe details: name, ingredients, calories, protein, carbs, fat, cost, prep_time
3. Create a consolidated shopping list with quantities scaled for {household_size} people
4. Balance prep time throughout the week (save longer recipes for weekends if needed)

Return ONLY valid JSON like:
{{
  "weekly_plan": {{
    "monday": {{
      "breakfast": {{"name": "Oatmeal", "ingredients": ["oats", "milk", "honey"], "calories": 300, "protein": 10, "carbs": 50, "fat": 5, "cost": 1.50, "prep_time": 10}},
      "lunch": {{"name": "Chicken Salad", "ingredients": ["chicken", "lettuce"], "calories": 400, "protein": 35, "carbs": 15, "fat": 20, "cost": 4.00, "prep_time": 15}},
      "dinner": {{"name": "Pasta", "ingredients": ["pasta", "sauce"], "calories": 600, "protein": 20, "carbs": 80, "fat": 15, "cost": 3.50, "prep_time": 25}}
    }},
    "tuesday": {{ ... }},
    ...
  }},
  "shopping_list": [{{"item": "chicken breast", "quantity": "500g"}}, ...]
}}
""",
        "created": "08-12-2025",
    }
}


def get_prompt(version="latest"):
    """Get system prompts by version"""
    if version == "latest":
        return PROMPTS[max(PROMPTS.keys())]
    return PROMPTS.get(version, PROMPTS["v1.0"])


def get_nutritionist_prompt(version="latest") -> str:
    """Get nutritionist RAG prompt by version"""
    if version == "latest":
        version = max(NUTRITIONIST_RAG_PROMPTS.keys())
    return NUTRITIONIST_RAG_PROMPTS.get(version, NUTRITIONIST_RAG_PROMPTS["v1.0"])["prompt"]


def get_budget_prompt(version="latest") -> str:
    """Get budget RAG prompt by version"""
    if version == "latest":
        version = max(BUDGET_RAG_PROMPTS.keys())
    return BUDGET_RAG_PROMPTS.get(version, BUDGET_RAG_PROMPTS["v1.0"])["prompt"]


def get_curator_prompt(version="latest") -> str:
    """Get curator RAG prompt by version"""
    if version == "latest":
        version = max(CURATOR_RAG_PROMPTS.keys())
    return CURATOR_RAG_PROMPTS.get(version, CURATOR_RAG_PROMPTS["v1.0"])["prompt"]


def get_scheduler_prompt(version="latest") -> str:
    """Get scheduler RAG prompt by version"""
    if version == "latest":
        version = max(SCHEDULER_RAG_PROMPTS.keys())
    return SCHEDULER_RAG_PROMPTS.get(version, SCHEDULER_RAG_PROMPTS["v1.0"])["prompt"]


def get_rag_prompt(agent_name: str, version="latest") -> str:
    """Get RAG prompt by agent name and version (backward compatible)"""
    getters = {
        "nutritionist": get_nutritionist_prompt,
        "budget": get_budget_prompt,
        "curator": get_curator_prompt,
        "scheduler": get_scheduler_prompt,
    }
    getter = getters.get(agent_name)
    if getter:
        return getter(version)
    return ""
