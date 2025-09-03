# agents/user_insight.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Agent.UserInsight")


class UserInsightAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/user_insight.yaml", config=config)
        self.logger = logging.getLogger("Agent.UserInsight")
        self.logger.info("UserInsightAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        用户洞察 Agent：基于任务和用户数据生成深度洞察报告
        :param context: 包含以下字段：
                        - task: 洞察任务描述（必填）
                        - user_data: 用户行为/问卷/画像数据（可选）
                        - segment: 目标用户群体（可选，如 'Z世代', '新中产'）
                        - source: 数据来源（可选，如 'CRM', '问卷', '埋点'）
                        - ceo_goal: 当前公司战略目标（可选）
                        - instruction: 输出格式或分析深度要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        task = context.get("task", "")
        user_data = context.get("user_data", "无详细数据")  # 此处可调用用户历史数据，业务系统~~~
        segment = context.get("segment", "泛用户群体")
        source = context.get("source", "未知来源")
        ceo_goal = context.get("ceo_goal", "").strip() or self.config.get("ceo_goal", "无明确战略目标")
        instruction = context.get("instruction", "输出结构化洞察，包含心理动机、行为模式、消费驱动力")

        # === 2. 参数校验（软校验）===
        if not isinstance(task, str):
            error_msg = f"UserInsightAgent.run() 参数 'task' 必须是字符串，但得到: {type(task)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not task.strip():
            logger.warning("task 为空，使用默认任务")
            task = "分析30-40岁女性用户对健康食品的购买决策因素"

        clean_task = task.strip()

        # === 3. 脱敏日志记录 ===
        log_task = self._truncate(clean_task, max_len=80)
        self.logger.info(f"UserInsightAgent 开始执行任务: {log_task} | 用户群体: {segment} | 数据来源: {source}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "task": clean_task,
            "user_data": user_data,
            "segment": segment,
            "source": source,
            "ceo_goal": ceo_goal,
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("UserInsightAgent 成功生成用户洞察报告")
            return {
                "status": "success",
                "output": result,
                "user_insight": result  # 可用于后续产品设计、内容创作或广告投放
            }
        except Exception as e:
            self.logger.error(f"UserInsightAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
