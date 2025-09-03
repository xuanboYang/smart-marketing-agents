# agents/social_media.py
from .base_agent import BaseAgent
import logging
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Agent.SocialMedia")


class SocialMediaAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/social_media.yaml", config)
        self.logger = logging.getLogger("Agent.SocialMedia")
        self.logger.info("SocialMediaAgent 初始化完成")

    def run(self, task: str) -> str:
        """
        根据社交媒体任务生成内容或策略
        :param task: 任务描述，如 "为新品防晒霜写一条小红书种草文案"
        :return: 生成的内容或策略建议
        """
        # ✅ 输入验证
        if not isinstance(task, str):
            error_msg = f"SocialMediaAgent.run() 参数 task 必须是字符串，但得到: {type(task)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        if not task.strip():
            logger.warning("task 为空，使用默认任务")
            task = "为618大促写一条微博宣传文案，突出限时优惠"

        clean_task = task.strip()

        # ✅ 安全日志：避免记录过长或敏感内容
        log_task = clean_task
        if len(log_task) > 80:
            log_task = log_task[:77] + "..."

        self.logger.info(f"SocialMediaAgent 开始执行任务: {log_task}")

        input_data = {"task": clean_task}

        try:
            result = self.execute(input_data)
            self.logger.info("SocialMediaAgent 成功生成社交媒体内容")
            return result

        except Exception as e:
            self.logger.error(f"SocialMediaAgent 执行失败: {str(e)}", exc_info=True)
            raise
