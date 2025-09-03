# agents/ad_optimizer_agent.py

from .base_agent import BaseAgent
import logging

logger = logging.getLogger("Agent.AdOptimizer")


class AdOptimizerAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/ad_optimizer.yaml", config=config)
        self.logger = logging.getLogger("Agent.AdOptimizer")
        self.logger.info("AdOptimizerAgent 初始化完成")

    def run(self, context: dict) -> dict:
        """
        广告投放优化 Agent
        :param context: 包含以下字段：
                        - goal: 优化目标（如 "提升CTR"）
                        - daily_budget: 日预算（元）
                        - platform: 投放平台（可选）
                        - instruction: 额外要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        goal = context.get("goal", "")
        daily_budget = context.get("daily_budget", 0)
        platform = context.get("platform", "未知平台")
        instruction = context.get("instruction", "")

        # === 2. 参数校验（软校验）===
        if not isinstance(goal, str) or not goal.strip():
            error_msg = f"AdOptimizerAgent.run() 参数 'goal' 不能为空，但得到: {goal}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not isinstance(daily_budget, (int, float)) or daily_budget < 0:
            error_msg = f"AdOptimizerAgent.run() 参数 'daily_budget' 必须是非负数，但得到: {daily_budget}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        self.logger.info(f"AdOptimizerAgent 开始执行，目标: {goal}, 预算: {daily_budget}元, 平台: {platform}")

        # === 3. 构造 LLM 输入 ===
        input_data = {
            "goal": goal.strip(),
            "daily_budget": daily_budget,
            "platform": platform,
            "instruction": instruction
        }

        # === 4. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("AdOptimizerAgent 执行成功")
            return {
                "status": "success",
                "output": result,
                "ad_strategy": result  # 可后续解析为 JSON 或结构化数据
            }
        except Exception as e:
            self.logger.error(f"AdOptimizerAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }