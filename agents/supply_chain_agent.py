# agents/supply_chain_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.SupplyChain")


class SupplyChainAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/supply_chain.yaml", config)
        self.logger = logging.getLogger("Agent.SupplyChain")
        self.logger.info("SupplyChainAgent 初始化完成")

    def run(self, stock_issue: str) -> str:
        """
        针对库存问题生成供应链应对方案
        :param stock_issue: 库存问题描述，如 "热销SKU库存仅剩30%"
        :return: 供应链方案（JSON字符串）
        """
        if not isinstance(stock_issue, str):
            error_msg = f"SupplyChainAgent.run() 参数 stock_issue 必须是字符串，但得到: {type(stock_issue)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        if not stock_issue.strip():
            logger.warning("stock_issue 为空，使用默认问题")
            stock_issue = "部分热销SKU库存低于安全线"

        clean_issue = stock_issue.strip()
        log_issue = clean_issue if len(clean_issue) <= 80 else clean_issue[:77] + "..."
        self.logger.info(f"SupplyChainAgent 开始分析库存问题: {log_issue}")

        input_data = {"ceo_goal": self.config.get("ceo_goal", "无明确目标"), "stock_issue": clean_issue}

        try:
            result = self.execute(input_data)
            self.logger.info("SupplyChainAgent 成功生成供应链方案")
            return result
        except Exception as e:
            self.logger.error(f"SupplyChainAgent 执行失败: {str(e)}", exc_info=True)
            raise
