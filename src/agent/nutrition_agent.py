from src.agent.core import BaseAgent, llm_json


class NutritionistAgent(BaseAgent):
    def run(self, user_request, meals=None, **kwargs):
        # Extract profile constraints
        target_calories = user_request.get("calories", 2000)
        protein_min = user_request.get("protein_min", 50)
        carbs_max = user_request.get("carbs_max")
        fat_max = user_request.get("fat_max")
        dietary_restrictions = user_request.get("dietary_restrictions", [])
        preferences = user_request.get("preferences", "balanced")

        # Get recipes from RAG
        query = f"meals for {preferences}"
        recipes = self.rag.search(query, top_k=15) if self.rag else []

        if not recipes:
            return {}

        # Build RAG-augmented prompt with profile constraints
        prompt = self.rag_prompt_template.format(
            target_calories=target_calories,
            protein_min=protein_min,
            carbs_max=carbs_max if carbs_max else "No limit",
            fat_max=fat_max if fat_max else "No limit",
            dietary_restrictions=(
                ", ".join(dietary_restrictions) if dietary_restrictions else "None"
            ),
            preferences=preferences,
            recipes=self.format_recipes(recipes),
        )

        # Call LLM for evaluation
        result = llm_json(prompt)

        # Fallback to tool-based evaluation if LLM fails
        if not result:
            result = {}
            for r in recipes:
                score = self.tools["nutrition"].evaluate(
                    r,
                    target_calories=target_calories,
                    protein_min=protein_min,
                    carbs_max=carbs_max,
                    fat_max=fat_max,
                )
                result[r["name"]] = score

        return result
