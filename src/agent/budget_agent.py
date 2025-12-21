from src.agent.core import BaseAgent, llm_json


class BudgetAgent(BaseAgent):
    def run(self, user_request, meals=None, **kwargs):
        # Extract profile constraints
        weekly_budget = user_request.get("budget", 50)
        household_size = user_request.get("household_size", 1)
        meals_per_day = user_request.get("meals_per_day", 3)
        preferences = user_request.get("preferences", "")

        # Calculate per meal budget
        total_meals = 7 * meals_per_day
        per_meal_budget = weekly_budget / total_meals if total_meals > 0 else 0

        # Get recipes from RAG
        query = f"affordable meals {preferences}"
        recipes = self.rag.search(query, top_k=15) if self.rag else []

        if not recipes:
            return {}

        # Build RAG augmented prompt with profile constraints
        prompt = self.rag_prompt_template.format(
            weekly_budget=weekly_budget,
            household_size=household_size,
            meals_per_day=meals_per_day,
            per_meal_budget=per_meal_budget,
            preferences=preferences,
            recipes=self.format_recipes(recipes),
        )

        # Call LLM for evaluation
        result = llm_json(prompt)

        # Fallback to tool-based evaluation if LLM fails
        if not result:
            result = {}
            for r in recipes:
                score = self.tools["budget"].evaluate(
                    r,
                    weekly_budget=weekly_budget,
                    household_size=household_size,
                    meals_per_day=meals_per_day,
                )
                result[r["name"]] = score

        return result
