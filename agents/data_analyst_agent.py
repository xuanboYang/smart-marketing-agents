# agents/data_analyst_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.DataAnalyst")


class DataAnalystAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/data_analyst.yaml", config=config)
        self.logger = logging.getLogger("Agent.DataAnalyst")
        self.logger.info("DataAnalystAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        数据分析师 Agent：根据监控任务生成数据监控与分析策略
        :param context: 包含以下字段：
                        - monitoring_task: 监控任务描述（必填）
                        - ceo_goal: CEO 战略目标（可选）
                        - kpis: 关键指标列表（可选）
                        - instruction: 输出格式或风格要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        monitoring_task = context.get("monitoring_task", "")
        ceo_goal = context.get("ceo_goal", "无明确战略目标")
        kpis = context.get("kpis", [])
        instruction = context.get("instruction", "输出结构清晰的监控方案，包含指标、频率、告警阈值")

        # === 2. 参数校验（软校验）===
        if not isinstance(monitoring_task, str):
            error_msg = f"DataAnalystAgent.run() 参数 'monitoring_task' 必须是字符串，但得到: {type(monitoring_task)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not monitoring_task.strip():
            logger.warning("monitoring_task 为空，使用默认任务")
            monitoring_task = "实时监控核心转化指标"

        clean_task = monitoring_task.strip()

        # === 3. 脱敏日志记录 ===
        log_task = self._truncate(clean_task, max_len=80)
        self.logger.info(f"DataAnalystAgent 开始处理 | 任务: {log_task}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "monitoring_task": clean_task,
            "ceo_goal": ceo_goal,
            "kpis": ", ".join(kpis) if isinstance(kpis, list) else str(kpis),
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("DataAnalystAgent 成功生成监控方案")
            return {
                "status": "success",
                "output": result,
                "monitoring_plan": result  # 可被后续系统解析或展示
            }
        except Exception as e:
            self.logger.error(f"DataAnalystAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
