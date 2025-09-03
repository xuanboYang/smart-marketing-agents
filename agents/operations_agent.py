# agents/operations_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.Operations")


class OperationsAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/operations.yaml", config)
        self.logger = logging.getLogger("Agent.Operations")
        self.logger.info("OperationsAgent 初始化完成")

    def run(self, conversion_issue: str) -> str:
        """
        针对转化问题生成页面优化策略
        :param conversion_issue: 转化问题描述，如 "商品页跳出率高"
        :return: 页面优化方案（JSON字符串）
        """
        if not isinstance(conversion_issue, str):
            error_msg = f"OperationsAgent.run() 参数 conversion_issue 必须是字符串，但得到: {type(conversion_issue)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        if not conversion_issue.strip():
            logger.warning("conversion_issue 为空，使用默认问题")
            conversion_issue = "商品详情页跳出率过高"

        clean_issue = conversion_issue.strip()
        log_issue = clean_issue if len(clean_issue) <= 80 else clean_issue[:77] + "..."
        self.logger.info(f"OperationsAgent 开始分析转化问题: {log_issue}")

        input_data = {"ceo_goal": self.config.get("ceo_goal", "无明确目标"), "conversion_issue": clean_issue}

        try:
            result = self.execute(input_data)
            self.logger.info("OperationsAgent 成功生成页面优化方案")
            return result
        except Exception as e:
            self.logger.error(f"OperationsAgent 执行失败: {str(e)}", exc_info=True)
            raise
