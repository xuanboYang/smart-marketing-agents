# agents/product_manager_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.ProductManager")


class ProductManagerAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/product_manager.yaml", config=config)
        self.logger = logging.getLogger("Agent.ProductManager")
        self.logger.info("ProductManagerAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        产品经理 Agent：根据产品问题生成迭代方案
        :param context: 包含以下字段：
                        - product_issue: 产品问题描述（必填）
                        - ceo_goal: CEO 战略目标（可选）
                        - user_feedback: 用户反馈摘要（可选）
                        - priority: 问题优先级（可选，如 '高', '中', '低'）
                        - instruction: 输出格式或风格要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数（明确优先级）===
        product_issue = (
                context.get("product_issue") or
                context.get("instruction") or
                context.get("task", "")
        )
        ceo_goal = context.get("ceo_goal", "").strip() or self.config.get("ceo_goal", "无明确战略目标")
        user_feedback = context.get("user_feedback", "无用户反馈")
        priority = context.get("priority", "中")
        instruction = context.get("instruction", "输出结构清晰的迭代方案，包含功能点、排期建议、预期效果")

        # === 2. 参数校验（软校验）===
        if not isinstance(product_issue, str):
            error_msg = f"ProductManagerAgent.run() 参数 'product_issue' 必须是字符串，但得到: {type(product_issue)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not product_issue.strip():
            logger.warning("product_issue 为空，使用默认问题")
            product_issue = "核心功能使用率低"

        clean_issue = product_issue.strip()

        # === 3. 脱敏日志记录 ===
        log_issue = self._truncate(clean_issue, max_len=80)
        self.logger.info(f"ProductManagerAgent 开始分析 | 问题: {log_issue} | 优先级: {priority}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "product_issue": clean_issue,
            "ceo_goal": ceo_goal,
            "user_feedback": user_feedback,
            "priority": priority,
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("ProductManagerAgent 成功生成产品迭代方案")
            return {
                "status": "success",
                "output": result,
                "iteration_plan": result  # 可用于后续技术评审或开发任务生成
            }
        except Exception as e:
            self.logger.error(f"ProductManagerAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
