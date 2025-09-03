# agents/data_analyst_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.DataAnalyst")


class DataAnalystAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/data_analyst.yaml", config)
        self.logger = logging.getLogger("Agent.DataAnalyst")
        self.logger.info("DataAnalystAgent 初始化完成")

    def run(self, monitoring_task: str) -> str:
        """
        针对监控任务生成数据监控策略
        :param monitoring_task: 监控任务描述，如 "实时监控支付成功率"
        :return: 监控方案（JSON字符串）
        """
        if not isinstance(monitoring_task, str):
            error_msg = f"DataAnalystAgent.run() 参数 monitoring_task 必须是字符串，但得到: {type(monitoring_task)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        if not monitoring_task.strip():
            logger.warning("monitoring_task 为空，使用默认任务")
            monitoring_task = "实时监控核心转化指标"

        clean_task = monitoring_task.strip()
        log_task = clean_task if len(clean_task) <= 80 else clean_task[:77] + "..."
        self.logger.info(f"DataAnalystAgent 开始处理监控任务: {log_task}")

        input_data = {"ceo_goal": self.config.get("ceo_goal", "无明确目标"), "monitoring_task": clean_task}

        try:
            result = self.execute(input_data)
            self.logger.info("DataAnalystAgent 成功生成监控方案")
            return result
        except Exception as e:
            self.logger.error(f"DataAnalystAgent 执行失败: {str(e)}", exc_info=True)
            raise
