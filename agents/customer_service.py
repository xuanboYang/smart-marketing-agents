# agents/customer_service.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any
import re

# 创建专属 logger
logger = logging.getLogger("Agent.CustomerService")


class CustomerServiceAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/customer_service.yaml", config=config)
        self.logger = logging.getLogger("Agent.CustomerService")
        self.logger.info("CustomerServiceAgent 初始化完成")

    def _sanitize_log(self, text: str, max_len: int = 100) -> str:
        """
        脱敏日志：隐藏手机号、订单号、身份证等敏感信息
        """
        # 示例脱敏规则（可根据实际需求扩展）
        text = re.sub(r"1[3-9]\d{9}", "138****8888", text)  # 手机号
        text = re.sub(r"\b[A-Za-z0-9]{16,}\b", "ORDER_XXXXXX", text)  # 订单号
        text = re.sub(r"\b\d{17}[\dX]\b", "ID_XXXXXX", text)  # 身份证
        return self._truncate(text, max_len)

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        客服 Agent：根据用户问题生成专业、合规的回复
        :param context: 包含以下字段：
                        - user_query: 用户问题（必填）
                        - user_level: 用户等级（可选，如 VIP）
                        - order_context: 订单信息上下文（可选）
                        - instruction: 回复风格要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        user_query = context.get("user_query", "")
        user_level = context.get("user_level", "普通用户")
        order_context = context.get("order_context", "")
        instruction = context.get("instruction", "礼貌、专业、简洁")

        # === 2. 参数校验（软校验）===
        if not isinstance(user_query, str):
            error_msg = f"CustomerServiceAgent.run() 参数 'user_query' 必须是字符串，但得到: {type(user_query)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not user_query.strip():
            logger.warning("user_query 为空，使用默认问题")
            user_query = "我想咨询一下订单问题"

        clean_query = user_query.strip()

        # === 3. 脱敏日志记录 ===
        log_query = self._sanitize_log(clean_query)
        self.logger.info(f"CustomerServiceAgent 开始处理 | 问题: {log_query} | 用户等级: {user_level}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "user_query": clean_query,
            "user_level": user_level,
            "order_context": order_context,
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("CustomerServiceAgent 成功生成回复")
            return {
                "status": "success",
                "output": result,
                "reply": result  # 可用于后续流程或直接返回给前端
            }
        except Exception as e:
            self.logger.error(f"CustomerServiceAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
