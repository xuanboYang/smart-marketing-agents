# agents/growth_hacker.py
from .base_agent import BaseAgent
import logging
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Agent.GrowthHacker")


class GrowthHackerAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/growth_hacker.yaml", config)
        self.logger = logging.getLogger("Agent.GrowthHacker")
        self.logger.info("GrowthHackerAgent 初始化完成")

    def run(self, funnel_issue: str) -> str:
        """
        针对转化漏斗中的问题，生成增长黑客策略
        :param funnel_issue: 漏斗问题描述，如 "注册转化率低"
        :return: 生成的增长策略建议
        """
        # ✅ 输入验证
        if not isinstance(funnel_issue, str):
            error_msg = f"GrowthHackerAgent.run() 参数 funnel_issue 必须是字符串，但得到: {type(funnel_issue)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        if not funnel_issue.strip():
            logger.warning("funnel_issue 为空，使用默认问题")
            funnel_issue = "用户从加购到支付的转化率低"

        clean_issue = funnel_issue.strip()

        # ✅ 安全日志：避免记录敏感业务数据
        log_issue = clean_issue
        if len(log_issue) > 80:
            log_issue = log_issue[:77] + "..."

        self.logger.info(f"GrowthHackerAgent 开始分析漏斗问题: {log_issue}")

        input_data = {"funnel_issue": clean_issue}

        try:
            result = self.execute(input_data)
            self.logger.info("GrowthHackerAgent 成功生成增长策略")
            return result

        except Exception as e:
            self.logger.error(f"GrowthHackerAgent 执行失败: {str(e)}", exc_info=True)
            raise
