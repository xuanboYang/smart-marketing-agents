# agents/ceo.py

from agents.base_agent import BaseAgent
import logging

logger = logging.getLogger("Agent.CEO")


class CEOAgent(BaseAgent):
    def __init__(self, config):
        super().__init__(prompt_path="prompts/ceo.yaml", config=config)
        self.logger = logging.getLogger("Agent.CEO")
        self.logger.info("CEOAgent 初始化完成")

    def run(self, context: dict) -> dict:
        """
        CEOAgent：接收用户输入，制定公司级战略目标
        :param context: 包含用户输入等信息的字典，例如：
                        {
                          "user_input": "我们要在618卖爆防晒霜",
                          "task": "制定战略目标",
                          "instruction": "输出清晰可执行的GMV目标"
                        }
        :return: 结构化结果
        """
        print(f"CEOAgent.run() 参数, context: {context}")
        # === 1. 提取参数 ===
        user_input = context.get("user_input", "")
        task = context.get("task", "制定战略目标")
        instruction = context.get("instruction", "")
        budget = self.config.get('budget', 1000000)  # 默认100万

        # === 2. 参数校验 ===
        if not isinstance(user_input, str):
            error_msg = f"CEOAgent.run() 参数 user_input 必须是字符串，但得到: {type(user_input)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not user_input.strip():
            error_msg = "CEOAgent.run() user_input 不能为空"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        clean_input = user_input.strip()
        log_input = self._truncate(clean_input)
        self.logger.info(f"CEOAgent 接收到任务: {log_input}")

        # === 3. 构造 LLM 输入 ===
        input_data = {
            "user_input": clean_input,
            "budget": budget,
            "budget_w": budget // 10000,  # 转为“万元”单位
            "task": task,
            "instruction": instruction
        }

        # === 4. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("CEOAgent 成功生成战略目标")
            return {
                "status": "success",
                "output": result,
                "ceo_goal": result  # 可被后续 Agent 使用
            }
        except Exception as e:
            self.logger.error(f"CEOAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
