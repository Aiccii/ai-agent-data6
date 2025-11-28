# main.py
from src.agent import (
    NutritionistAgent,
    BudgetAgent,
    RecipeCuratorAgent,
    SchedulerAgent,
    Coordinator,
    NutritionTools,
    BudgetTools,
    RecipeTools,
    ScheduleTools,
)

def create_agents(version="latest"):
    return [
        NutritionistAgent("nutritionist", version=version,
                          tools={"nutrition": NutritionTools()}),

        BudgetAgent("budget", version=version,
                    tools={"budget": BudgetTools()}),

        RecipeCuratorAgent("curator", version=version,
                           tools={"recipes": RecipeTools()}),

        SchedulerAgent("scheduler", version=version,
                       tools={"schedule": ScheduleTools()}),
    ]


if __name__ == "__main__":
    agents = create_agents(version="v1.1")
    coordinator = Coordinator(agents)

    user_input = {
        "calories": 2200,
        "budget": 40,
        "preferences": ["high-protein", "quick"]
    }

    results = coordinator.run_all(user_input)
    print(results)
