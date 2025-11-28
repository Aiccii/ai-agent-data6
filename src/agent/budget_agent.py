from .core import BaseAgent, llm


class BudgetAgent(BaseAgent):
    def run(self, user_request, meals):
        budget = user_request.get("budget", 50)
        results = {m: self.tools["budget"].evaluate(meals[m], budget) for m in meals}
        return results