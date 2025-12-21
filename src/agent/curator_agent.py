from src.agent.core import BaseAgent, llm_json


class RecipeCuratorAgent(BaseAgent):
    def run(self, user_request, meals=None, **kwargs):
        nutrition_scores = kwargs.get("nutrition_scores", {})
        budget_scores = kwargs.get("budget_scores", {})
        # Extract profile constraints
        profile_name = user_request.get("profile_name", "Custom Profile")
        dietary_restrictions = user_request.get("dietary_restrictions", [])
        goals = user_request.get("goals", [])
        max_prep_time = user_request.get("max_prep_time", 45)
        household_size = user_request.get("household_size", 1)

        # Get all scored recipes
        recipes = self.rag.get_all() if self.rag else []

        # Build RAG augmented prompt with profile constraints
        prompt = self.rag_prompt_template.format(
            profile_name=profile_name,
            dietary_restrictions=(
                ", ".join(dietary_restrictions) if dietary_restrictions else "None"
            ),
            goals=", ".join(goals) if goals else "General healthy eating",
            max_prep_time=max_prep_time,
            household_size=household_size,
            user_request=str(user_request),
            nutrition_scores=str(nutrition_scores),
            budget_scores=str(budget_scores),
            recipes=self.format_recipes(recipes),
        )

        # Call LLM for selection
        result = llm_json(prompt)

        # Fallback: select top-scored meals with filtering
        if not result or "selected_meals" not in result:
            # Filter by restrictions first
            filtered_recipes = self.tools["recipes"].filter_by_restrictions(
                recipes, dietary_restrictions=dietary_restrictions, max_prep_time=max_prep_time
            )

            # Score and sort
            combined = {}
            for r in filtered_recipes:
                name = r["name"]
                n_score = nutrition_scores.get(name, {}).get("score", 0.5)
                b_score = budget_scores.get(name, {}).get("score", 0.5)
                combined[name] = (n_score + b_score) / 2

            sorted_meals = sorted(combined.items(), key=lambda x: x[1], reverse=True)
            result = {"selected_meals": [m[0] for m in sorted_meals[:21]]}

        return result
