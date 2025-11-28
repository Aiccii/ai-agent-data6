from .core import BaseAgent, llm


class RecipeCuratorAgent(BaseAgent):
    def run(self, user_request, nutrition_scores, budget_scores, meals):
        # Combine info and optionally call LLM
        prompt = f"""
        User request: {user_request}
        Meals: {list(meals.keys())}
        Nutrition scores: {nutrition_scores}
        Budget scores: {budget_scores}
        Pick the 7 best meals for a weekly plan. Return JSON with selected_meals.
        """
        try:
            return {"selected_meals": llm(prompt)["selected_meals"]}
        except:
            # fallback using tools
            return {"selected_meals": list(meals.keys())[:7]}