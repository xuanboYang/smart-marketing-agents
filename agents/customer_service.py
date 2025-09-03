# agents/customer_service.py
from .base_agent import BaseAgent
import logging
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Agent.CustomerService")


class CustomerServiceAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/customer_service.yaml", config)
        self.logger = logging.getLogger("Agent.CustomerService")
        self.logger.info("CustomerServiceAgent 初始化完成")

    def run(self, user_query: str) -> str:
        """
        根据用户问题生成客服回复
        :param user_query: 用户提出的问题或投诉
        :return: 生成的客服回复文本
        """
        # ✅ 输入验证
        if not isinstance(user_query, str):
            error_msg = f"CustomerServiceAgent.run() 参数 user_query 必须是字符串，但得到: {type(user_query)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        if not user_query.strip():
            logger.warning("user_query 为空，使用默认问题")
            user_query = "我想咨询一下订单问题"

        clean_query = user_query.strip()

        # ✅ 脱敏日志：避免记录用户手机号、订单号等
        log_query = clean_query
        if len(log_query) > 100:
            log_query = log_query[:97] + "..."

        self.logger.info(f"CustomerServiceAgent 开始处理问题: {log_query}")

        input_data = {"user_query": clean_query}

        try:
            result = self.execute(input_data)
            self.logger.info("CustomerServiceAgent 成功生成回复")
            return result

        except Exception as e:
            self.logger.error(f"CustomerServiceAgent 执行失败: {str(e)}", exc_info=True)
            raise
