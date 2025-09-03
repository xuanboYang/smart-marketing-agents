# agents/ceo.py
import logging
from agents.base_agent import BaseAgent

logger = logging.getLogger("Agent.CEO")


class CEOAgent(BaseAgent):
    def __init__(self, config):
        super().__init__("prompts/ceo.yaml", config)
        self.logger = logger

    def run(self, user_input: str):
        self.logger.info(f"CEO 接收到任务: {user_input}")
        input_data = {
            "user_input": user_input,
            "budget": self.config.get('budget', 100) // 10000
        }
        try:
            result = self.execute(input_data)
            self.logger.info("CEO 决策完成")
            return result
        except Exception as e:
            self.logger.error(f"CEO 执行失败: {str(e)}", exc_info=True)
            raise
