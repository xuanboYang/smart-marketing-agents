from .base_agent import BaseAgent


class AdOptimizerAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/ad_optimizer.yaml", config)

    def run(self, goal: str, daily_budget: int) -> str:
        input_data = {
            "goal": goal,
            "daily_budget": daily_budget
        }
        return self.execute(input_data)
