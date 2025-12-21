from src.agent.core import BaseAgent, llm_json


class SchedulerAgent(BaseAgent):
    def run(self, user_request, meals=None, **kwargs):
        selected_meals = kwargs.get("selected_meals", meals or [])
        # Extract profile constraints
        household_size = user_request.get("household_size", 1)
        meals_per_day = user_request.get("meals_per_day", 3)
        max_prep_time = user_request.get("max_prep_time", 45)

        # Get full recipe details for selected meals
        all_recipes = self.rag.get_all() if self.rag else []
        selected_recipes = [r for r in all_recipes if r["name"] in selected_meals]

        # Build RAG-augmented prompt with profile constraints
        prompt = self.rag_prompt_template.format(
            household_size=household_size,
            meals_per_day=meals_per_day,
            max_prep_time=max_prep_time,
            selected_meals=str(selected_meals),
            recipes=self.format_recipes(selected_recipes),
        )

        # Call LLM for scheduling
        result = llm_json(prompt)

        # Fallback to tool-based scheduling
        if not result or "weekly_plan" not in result:
            result = self.tools["schedule"].build(
                selected_recipes if selected_recipes else selected_meals,
                household_size=household_size,
                meals_per_day=meals_per_day,
            )
        else:
            # LLM provided weekly_plan - rebuild shopping list with proper pricing data
            # Extract all assigned meals from the weekly plan
            all_assigned_meals = []
            for day_meals in result.get("weekly_plan", {}).values():
                if isinstance(day_meals, dict):
                    for slot, meal in day_meals.items():
                        if isinstance(meal, dict):
                            all_assigned_meals.append(meal)
                        elif isinstance(meal, str):
                            # Find full recipe data
                            for r in selected_recipes:
                                if r.get("name") == meal:
                                    all_assigned_meals.append(r)
                                    break

            # Use tool to build shopping list with portion-based pricing
            schedule_tool = self.tools["schedule"]
            shopping_list, shopping_total = schedule_tool._build_shopping_list(
                all_assigned_meals, household_size
            )
            result["shopping_list"] = shopping_list
            result["shopping_total"] = shopping_total

        return result
