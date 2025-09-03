# agents/content_creator.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Agent.ContentCreator")


class ContentCreatorAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/content_creator.yaml", config=config)
        self.logger = logging.getLogger("Agent.ContentCreator")
        self.logger.info("ContentCreatorAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        内容创作 Agent：根据产品卖点和语气生成营销文案
        :param context: 包含以下字段：
                        - product_benefits: 产品核心卖点（必填）
                        - tone: 文案语气，如 '活泼', '专业', '幽默'（可选）
                        - platform: 投放平台（可选，如抖音、小红书）
                        - audience: 目标用户（可选）
                        - instruction: 额外要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        product_benefits = context.get("product_benefits", "透气、环保、可回收利用")
        tone = context.get("tone", "专业")
        platform = context.get("platform", "通用平台")
        audience = context.get("audience", "大众用户")
        instruction = context.get("instruction", "")

        # === 2. 参数校验（软校验）===
        if not isinstance(product_benefits, str) or not product_benefits.strip():
            error_msg = f"ContentCreatorAgent.run() 参数 'product_benefits' 必须是非空字符串，但得到: {product_benefits}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not isinstance(tone, str):
            logger.warning("tone 参数无效，使用默认语气: '专业'")
            tone = "专业"

        clean_benefits = product_benefits.strip()
        clean_tone = tone.strip()
        log_benefits = self._truncate(clean_benefits, max_len=50)

        self.logger.info(f"ContentCreatorAgent 开始执行 | 卖点: {log_benefits} | 语气: {clean_tone} | 平台: {platform}")

        # === 3. 构造 LLM 输入 ===
        input_data = {
            "product_benefits": clean_benefits,
            "tone": clean_tone,
            "platform": platform,
            "audience": audience,
            "instruction": instruction
        }

        # === 4. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("ContentCreatorAgent 执行成功")
            return {
                "status": "success",
                "output": result,
                "copywriting": result  # 可被后续流程使用
            }
        except Exception as e:
            self.logger.error(f"ContentCreatorAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
