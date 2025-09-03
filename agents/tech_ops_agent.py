# agents/tech_ops_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.TechOps")


class TechOpsAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/tech_ops.yaml", config=config)
        self.logger = logging.getLogger("Agent.TechOps")
        self.logger.info("TechOpsAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        技术运维 Agent：针对系统技术风险生成保障与应对方案
        :param context: 包含以下字段：
                        - tech_risk: 技术风险描述（必填）
                        - ceo_goal: CEO 战略目标（可选）
                        - system_metrics: 当前系统指标（可选，如 QPS、延迟、错误率）
                        - impact_level: 影响等级（可选，如 '高', '中', '低'）
                        - deadline: 关键时间节点（可选，如 '618 20:00'）
                        - instruction: 输出格式或决策偏好（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        tech_risk = context.get("tech_risk", "")
        ceo_goal = context.get("ceo_goal", "").strip() or self.config.get("ceo_goal", "无明确战略目标")
        system_metrics = context.get("system_metrics", "无实时监控数据")
        impact_level = context.get("impact_level", "中")
        deadline = context.get("deadline", "无紧急时间点")
        instruction = context.get("instruction", "提供可执行的技术保障措施，包含预案、责任人、时间节点")

        # === 2. 参数校验（软校验）===
        if not isinstance(tech_risk, str):
            error_msg = f"TechOpsAgent.run() 参数 'tech_risk' 必须是字符串，但得到: {type(tech_risk)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not tech_risk.strip():
            logger.warning("tech_risk 为空，使用默认风险")
            tech_risk = "大促期间系统高并发压力"

        clean_risk = tech_risk.strip()

        # === 3. 脱敏日志记录 ===
        log_risk = self._truncate(clean_risk, max_len=80)
        self.logger.info(f"TechOpsAgent 开始处理技术风险: {log_risk} | 影响等级: {impact_level}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "tech_risk": clean_risk,
            "ceo_goal": ceo_goal,
            "system_metrics": system_metrics,
            "impact_level": impact_level,
            "deadline": deadline,
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("TechOpsAgent 成功生成技术保障方案")
            return {
                "status": "success",
                "output": result,
                "tech_ops_plan": result  # 可用于后续 DevOps 系统对接或告警通知
            }
        except Exception as e:
            self.logger.error(f"TechOpsAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
