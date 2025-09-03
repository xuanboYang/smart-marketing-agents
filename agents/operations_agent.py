# agents/operations_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.Operations")


class OperationsAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/operations.yaml", config=config)
        self.logger = logging.getLogger("Agent.Operations")
        self.logger.info("OperationsAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        运营优化 Agent：针对转化问题生成页面或流程优化策略
        :param context: 包含以下字段：
                        - conversion_issue: 转化问题描述（必填）
                        - ceo_goal: CEO 战略目标（可选）
                        - page_type: 页面类型（可选，如 '商品页', '注册页'）
                        - current_data: 当前数据表现（可选，如跳出率、停留时长）
                        - user_feedback: 用户反馈摘要（可选）
                        - instruction: 输出格式或风格要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        conversion_issue = context.get("conversion_issue", "")
        ceo_goal = context.get("ceo_goal", "无明确战略目标")
        page_type = context.get("page_type", "未知页面")
        current_data = context.get("current_data", "无数据")
        user_feedback = context.get("user_feedback", "无反馈")
        instruction = context.get("instruction", "提供可落地的优化建议，按优先级排序")

        # === 2. 参数校验（软校验）===
        if not isinstance(conversion_issue, str):
            error_msg = f"OperationsAgent.run() 参数 'conversion_issue' 必须是字符串，但得到: {type(conversion_issue)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not conversion_issue.strip():
            logger.warning("conversion_issue 为空，使用默认问题")
            conversion_issue = "商品详情页跳出率过高"

        clean_issue = conversion_issue.strip()

        # === 3. 脱敏日志记录 ===
        log_issue = self._truncate(clean_issue, max_len=80)
        self.logger.info(f"OperationsAgent 开始分析 | 问题: {log_issue} | 页面类型: {page_type}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "conversion_issue": clean_issue,
            "ceo_goal": ceo_goal,
            "page_type": page_type,
            "current_data": current_data,
            "user_feedback": user_feedback,
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("OperationsAgent 成功生成页面优化方案")
            return {
                "status": "success",
                "output": result,
                "optimization_plan": result  # 可用于后续设计或开发任务
            }
        except Exception as e:
            self.logger.error(f"OperationsAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
