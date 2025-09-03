# agents/cfo_agent.py

from .base_agent import BaseAgent
import logging

logger = logging.getLogger("Agent.CFO")


class CFOAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/cfo.yaml", config=config)
        logger.info("CFOAgent 初始化完成")

    def run(self, context: dict) -> dict:
        """
        统一接口：输入 dict，输出 dict
        """
        ceo_goal = context.get("ceo_goal", "")
        task = context.get("task", "")
        instruction = context.get("instruction", "")

        # 类型校验（软校验，返回错误而不是抛异常中断流程）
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
        log_goal = self._truncate(clean_goal)
        self.logger.info(f"CFOAgent 开始制定预算方案，目标: {log_goal}")

        # 构造 LLM 输入
        input_data = {
            "ceo_goal": clean_goal,
            "task": task,
            "instruction": instruction
        }

        try:
            result = self.execute_llm_chain(input_data)
            return {
                "status": "success",
                "output": result,
                "budget_plan": result  # 可后续解析为 JSON
            }
        except Exception as e:
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
