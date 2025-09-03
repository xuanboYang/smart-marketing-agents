# agents/growth_hacker.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Agent.GrowthHacker")


class GrowthHackerAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/growth_hacker.yaml", config=config)
        self.logger = logging.getLogger("Agent.GrowthHacker")
        self.logger.info("GrowthHackerAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        增长黑客 Agent：针对转化漏斗问题生成创新增长策略
        :param context: 包含以下字段：
                        - funnel_issue: 漏斗问题描述（必填）
                        - funnel_stage: 所处漏斗阶段（可选，如 '注册', '加购', '支付'）
                        - current_rate: 当前转化率（可选）
                        - target_rate: 目标转化率（可选）
                        - user_persona: 用户画像（可选）
                        - instruction: 输出风格或格式要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        funnel_issue = context.get("funnel_issue", "")
        funnel_stage = context.get("funnel_stage", "未知阶段")
        current_rate = context.get("current_rate", "未知")
        target_rate = context.get("target_rate", "未知")
        user_persona = context.get("user_persona", "通用用户")
        instruction = context.get("instruction", "提供可落地的增长实验建议")

        # === 2. 参数校验（软校验）===
        if not isinstance(funnel_issue, str):
            error_msg = f"GrowthHackerAgent.run() 参数 'funnel_issue' 必须是字符串，但得到: {type(funnel_issue)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not funnel_issue.strip():
            logger.warning("funnel_issue 为空，使用默认问题")
            funnel_issue = "用户从加购到支付的转化率低"

        clean_issue = funnel_issue.strip()

        # === 3. 脱敏日志记录 ===
        log_issue = self._truncate(clean_issue, max_len=80)
        self.logger.info(f"GrowthHackerAgent 开始分析 | 问题: {log_issue} | 阶段: {funnel_stage}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "funnel_issue": clean_issue,
            "funnel_stage": funnel_stage,
            "current_rate": current_rate,
            "target_rate": target_rate,
            "user_persona": user_persona,
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("GrowthHackerAgent 成功生成增长策略")
            return {
                "status": "success",
                "output": result,
                "growth_strategy": result  # 可用于后续实验设计或报告生成
            }
        except Exception as e:
            self.logger.error(f"GrowthHackerAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
