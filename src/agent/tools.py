class NutritionTools:
    def evaluate(self, meal_data):
        return {
            "calories_ok": meal_data.get("cal", 0) <= 2500,
            "macro_score": 0.85
        }

class BudgetTools:
    def evaluate(self, meal_data, budget):
        cost = meal_data.get("cost", 0)
        return {"weekly_cost": cost, "under_budget": cost <= budget, "cost_score": 0.9}

class RecipeTools:
    def select(self, meals, preferences):
        return list(meals.keys())[:3]  # fallback selection

class ScheduleTools:
    def build(self, selected_meals):
        return {
            "weekly_plan": {day: selected_meals[i % len(selected_meals)] for i, day in enumerate(
                ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]
            )},
            "shopping_list": ["ingredient1", "ingredient2"]
        }
