# agents/product_manager_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.ProductManager")


class ProductManagerAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/product_manager.yaml", config)
        self.logger = logging.getLogger("Agent.ProductManager")
        self.logger.info("ProductManagerAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> str:
        """
        根据产品问题生成迭代方案
        :param context: 包含 ceo_goal 和 product_issue 的字典
        :return: 产品迭代方案（JSON字符串）
        """
        # 提取必要字段
        ceo_goal = context.get("ceo_goal", "").strip() or self.config.get("ceo_goal", "无明确目标")
        product_issue = context.get("product_issue") or context.get("instruction") or context.get("task", "")

        if not isinstance(product_issue, str):
            error_msg = f"ProductManagerAgent.run() 参数 product_issue 必须是字符串，但得到: {type(product_issue)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        clean_issue = product_issue.strip()
        log_issue = clean_issue if len(clean_issue) <= 80 else clean_issue[:77] + "..."

        self.logger.info(f"ProductManagerAgent 开始分析产品问题: {log_issue}")

        # 构造输入数据
        input_data = {
            "ceo_goal": ceo_goal,
            "product_issue": clean_issue
        }

        try:
            result = self.execute(input_data)
            self.logger.info("ProductManagerAgent 成功生成产品迭代方案")
            return result
        except Exception as e:
            self.logger.error(f"ProductManagerAgent 执行失败: {str(e)}", exc_info=True)
            raise
