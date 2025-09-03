# agents/cfo_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.CFO")


class CFOAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/cfo.yaml", config)  # 假设父类支持 prompt_file 和 config
        self.logger = logging.getLogger("Agent.CFO")
        self.logger.info("CFOAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        根据上下文制定财务预算方案
        :param context: 包含任务信息的字典，例如:
                        {
                          "ceo_goal": "618期间GMV达1亿",
                          "task": "制定营销预算",
                          "instruction": "为618活动制定预算分配方案"
                        }
        :return: 字典格式结果
        """
        # === 1. 提取必要字段 ===
        ceo_goal = context.get("ceo_goal", "")
        task = context.get("task", "")
        instruction = context.get("instruction", "")
        expected_output = context.get("expected_output", "")

        # === 2. 参数校验（可选增强）===
        if not isinstance(ceo_goal, str):
            error_msg = f"CFOAgent.run() 参数 ceo_goal 必须是字符串，但得到: {type(ceo_goal)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not ceo_goal.strip():
            logger.warning("ceo_goal 为空，使用默认目标")
            ceo_goal = "618期间GMV突破1亿元"

        clean_goal = ceo_goal.strip()
        log_goal = clean_goal if len(clean_goal) <= 80 else clean_goal[:77] + "..."
        self.logger.info(f"CFOAgent 开始制定预算方案，目标: {log_goal}")

        # === 3. 构造 LLM 输入 ===
        input_data = {
            "ceo_goal": clean_goal,
            "task": task,
            "instruction": instruction,
            "expected_output": expected_output
        }

        try:
            result_str = self.execute(input_data)  # 假设 self.execute 返回字符串
            self.logger.info("CFOAgent 成功生成预算分配方案")

            return {
                "status": "success",
                "output": result_str,
                "budget_plan": result_str  # 可解析为 JSON
            }

        except Exception as e:
            self.logger.error(f"CFOAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
