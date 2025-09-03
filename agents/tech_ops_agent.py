# agents/tech_ops_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.TechOps")


class TechOpsAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/tech_ops.yaml", config)
        self.logger = logging.getLogger("Agent.TechOps")
        self.logger.info("TechOpsAgent 初始化完成")

    def run(self, tech_risk: str) -> str:
        """
        针对技术风险生成运维保障方案
        :param tech_risk: 技术风险描述，如 "高并发下支付网关超时"
        :return: 技术保障方案（JSON字符串）
        """
        if not isinstance(tech_risk, str):
            error_msg = f"TechOpsAgent.run() 参数 tech_risk 必须是字符串，但得到: {type(tech_risk)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        if not tech_risk.strip():
            logger.warning("tech_risk 为空，使用默认风险")
            tech_risk = "大促期间系统高并发压力"

        clean_risk = tech_risk.strip()
        log_risk = clean_risk if len(clean_risk) <= 80 else clean_risk[:77] + "..."
        self.logger.info(f"TechOpsAgent 开始处理技术风险: {log_risk}")

        input_data = {"ceo_goal": self.config.get("ceo_goal", "无明确目标"), "tech_risk": clean_risk}

        try:
            result = self.execute(input_data)
            self.logger.info("TechOpsAgent 成功生成技术保障方案")
            return result
        except Exception as e:
            self.logger.error(f"TechOpsAgent 执行失败: {str(e)}", exc_info=True)
            raise
