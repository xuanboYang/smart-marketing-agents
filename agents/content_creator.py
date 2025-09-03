# agents/content_creator.py
from .base_agent import BaseAgent
import logging
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Agent.ContentCreator")


class ContentCreatorAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/content_creator.yaml", config)
        self.logger = logging.getLogger("Agent.ContentCreator")
        self.logger.info("ContentCreatorAgent 初始化完成")

    def run(self, product_benefits: str, tone: str) -> str:
        """
        根据产品卖点和语气风格生成营销文案
        :param product_benefits: 产品核心卖点描述
        :param tone: 文案语气风格，如 '活泼', '专业', '幽默'
        :return: 生成的文案字符串
        """
        # ✅ 输入验证
        if not isinstance(product_benefits, str) or not product_benefits.strip():
            error_msg = f"ContentCreatorAgent.run() 参数 product_benefits 必须是非空字符串，但得到: {product_benefits}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not isinstance(tone, str) or not tone.strip():
            logger.warning("tone 参数为空或无效，使用默认语气: '专业'")
            tone = "专业"

        # ✅ 记录执行日志
        self.logger.info(f"ContentCreatorAgent 开始执行 | 卖点: {product_benefits[:50]}... | 语气: {tone}")

        input_data = {
            "product_benefits": product_benefits.strip(),
            "tone": tone.strip()
        }

        try:
            result = self.execute(input_data)
            self.logger.info("ContentCreatorAgent 执行成功")
            return result

        except Exception as e:
            self.logger.error(f"ContentCreatorAgent 执行失败: {str(e)}", exc_info=True)
            raise
