from curator_agent import RecipeCuratorAgent
from nutrition_agent import NutritionistAgent
from scheduler_agent import SchedulerAgent
from budget_agent import BudgetAgent
from .tools import NutritionTools, BudgetTools, RecipeTools, ScheduleTools

class MainAgent:
    def __init__(self, meals, version="latest"):
        self.meals = meals
        self.nutrition = NutritionistAgent("nutritionist", version, tools={"nutrition": NutritionTools()})
        self.budget = BudgetAgent("budget", version, tools={"budget": BudgetTools()})
        self.curator = RecipeCuratorAgent("curator", version, tools={"recipes": RecipeTools()})
        self.scheduler = SchedulerAgent("scheduler", version, tools={"schedule": ScheduleTools()})

    def run(self, user_request):
        nutrition_scores = self.nutrition.run(user_request, self.meals)
        budget_scores = self.budget.run(user_request, self.meals)

        curated = self.curator.run(user_request, nutrition_scores, budget_scores, self.meals)
        schedule = self.scheduler.run(user_request, curated["selected_meals"], self.meals)

        return {
            "nutrition_analysis": nutrition_scores,
            "budget_analysis": budget_scores,
            "selected_meals": curated["selected_meals"],
            "weekly_plan": schedule["weekly_plan"],
            "shopping_list": schedule["shopping_list"]
        }
