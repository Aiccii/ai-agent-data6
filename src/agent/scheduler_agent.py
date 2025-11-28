from .core import BaseAgent, llm


class SchedulerAgent(BaseAgent):
    def run(self, user_request, selected_meals, meals):
        return self.tools["schedule"].build(selected_meals)