# agents/user_insight.py
from .base_agent import BaseAgent
import logging
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Agent.UserInsight")


class UserInsightAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/user_insight.yaml", config)
        self.logger = logging.getLogger("Agent.UserInsight")
        self.logger.info("UserInsightAgent 初始化完成")

    def run(self, task: str) -> str:
        """
        根据任务生成用户洞察分析
        :param task: 任务描述，如 "分析Z世代对国潮品牌的消费心理"
        :return: 生成的用户洞察报告（JSON 字符串）
        """
        # ✅ 输入验证
        if not isinstance(task, str):
            error_msg = f"UserInsightAgent.run() 参数 task 必须是字符串，但得到: {type(task)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        if not task.strip():
            logger.warning("task 为空，使用默认任务")
            task = "分析30-40岁女性用户对健康食品的购买决策因素"

        clean_task = task.strip()

        # ✅ 安全日志：避免记录过长或敏感用户数据
        log_task = clean_task
        if len(log_task) > 80:
            log_task = log_task[:77] + "..."

        self.logger.info(f"UserInsightAgent 开始执行任务: {log_task}")

        input_data = {"task": clean_task}

        try:
            result = self.execute(input_data)
            self.logger.info("UserInsightAgent 成功生成用户洞察")
            return result

        except Exception as e:
            self.logger.error(f"UserInsightAgent 执行失败: {str(e)}", exc_info=True)
            raise
