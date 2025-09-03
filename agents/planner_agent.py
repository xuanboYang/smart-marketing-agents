# agents/planner_agent.py

from .base_agent import BaseAgent
import logging

logger = logging.getLogger("Agent.Planner")


class PlannerAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/planner.yaml", config)
        self.logger = logging.getLogger("Agent.Planner")
        self.logger.info("PlannerAgent 初始化完成")

    def run(self, context: dict) -> str:
        """
        生成执行计划
        :param context: 包含 ceo_goal, ceo_analysis 等字段
        :return: 执行计划（JSON字符串）
        """
        ceo_goal = context.get("ceo_goal", "").strip()
        ceo_analysis = context.get("ceo_analysis", "").strip()

        if not ceo_goal:
            logger.warning("PlannerAgent.run() 缺少 ceo_goal，使用默认目标")
            ceo_goal = "提升618活动GMV"

        log_goal = ceo_goal if len(ceo_goal) <= 80 else ceo_goal[:77] + "..."
        self.logger.info(f"PlannerAgent 开始制定执行计划，目标: {log_goal}")

        input_data = {
            "ceo_goal": ceo_goal,
            "ceo_analysis": ceo_analysis
        }

        try:
            result = self.execute(input_data)
            self.logger.info("PlannerAgent 成功生成执行计划")
            return result
        except Exception as e:
            self.logger.error(f"PlannerAgent 执行失败: {str(e)}", exc_info=True)
            raise
