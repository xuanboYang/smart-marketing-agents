# agents/cmo_agent.py

from deprecated import deprecated
from .base_agent import BaseAgent
import logging

# 创建专属 logger
logger = logging.getLogger("Agent.CMO")


@deprecated(version='1.0', reason="已由 CFOAgent 和 GrowthHackerAgent 分拆职责")
class CMOAgent(BaseAgent):
    """
    CMOAgent：首席营销官代理，负责制定整体营销战略
    """

    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/cmo.yaml", config=config)
        self.logger = logging.getLogger("Agent.CMO")
        self.logger.info("CMOAgent 初始化完成")

    def run(self, context: dict) -> dict:
        """
        统一接口：输入 dict，输出 dict
        :param context: 包含任务上下文，例如：
                        {
                          "ceo_goal": "618期间GMV达1亿",
                          "task": "制定整体营销策略",
                          "instruction": "输出包含渠道、预算、节奏的营销计划"
                        }
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        ceo_goal = context.get("ceo_goal", "")
        task = context.get("task", "")
        instruction = context.get("instruction", "")

        # === 2. 参数校验（软校验）===
        if not isinstance(ceo_goal, str):
            error_msg = f"CMOAgent.run() 参数 ceo_goal 必须是字符串，但得到: {type(ceo_goal)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not ceo_goal.strip():
            logger.warning("ceo_goal 为空，使用默认目标")
            ceo_goal = "提升品牌影响力和用户增长"

        clean_goal = ceo_goal.strip()
        log_goal = self._truncate(clean_goal)
        self.logger.info(f"CMOAgent 开始执行，目标: {log_goal}")

        # === 3. 构造 LLM 输入 ===
        input_data = {
            "ceo_goal": clean_goal,
            "task": task,
            "instruction": instruction
        }

        # === 4. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("CMOAgent 成功生成营销计划")
            return {
                "status": "success",
                "output": result,
                "marketing_strategy": result  # 可解析为 JSON
            }
        except Exception as e:
            self.logger.error(f"CMOAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
