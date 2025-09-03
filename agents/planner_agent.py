# agents/planner_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.Planner")


class PlannerAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/planner.yaml", config=config)
        self.logger = logging.getLogger("Agent.Planner")
        self.logger.info("PlannerAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        规划 Agent：根据 CEO 目标与分析，生成可执行的多步骤计划
        :param context: 包含以下字段：
                        - ceo_goal: CEO 战略目标（必填）
                        - ceo_analysis: 战略分析或背景说明（可选）
                        - instruction: 输出格式或风格要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        ceo_goal = context.get("ceo_goal", "").strip()
        ceo_analysis = context.get("ceo_analysis", "").strip()
        instruction = context.get("instruction", "输出结构清晰的执行计划，包含步骤、负责人、时间节点")

        # === 2. 参数校验（软校验）===
        if not isinstance(ceo_goal, str):
            error_msg = f"PlannerAgent.run() 参数 'ceo_goal' 必须是字符串，但得到: {type(ceo_goal)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not ceo_goal:
            logger.warning("PlannerAgent.run() 缺少 ceo_goal，使用默认目标")
            ceo_goal = "提升618活动GMV"

        # === 3. 脱敏日志记录 ===
        log_goal = self._truncate(ceo_goal, max_len=80)
        self.logger.info(f"PlannerAgent 开始制定执行计划，目标: {log_goal}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "ceo_goal": ceo_goal,
            "ceo_analysis": ceo_analysis,
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("PlannerAgent 成功生成执行计划")
            return {
                "status": "success",
                "output": result,
                "execution_plan": result  # 可用于后续任务分解或调度
            }
        except Exception as e:
            self.logger.error(f"PlannerAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
