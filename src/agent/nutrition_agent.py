from .core import BaseAgent, llm

class NutritionistAgent(BaseAgent):
    def run(self, user_request, meals):
        # fallback with tools
        results = {m: self.tools["nutrition"].evaluate(meals[m]) for m in meals}
        return results