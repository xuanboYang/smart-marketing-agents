# agents/supply_chain_agent.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

logger = logging.getLogger("Agent.SupplyChain")


class SupplyChainAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/supply_chain.yaml", config=config)
        self.logger = logging.getLogger("Agent.SupplyChain")
        self.logger.info("SupplyChainAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        供应链 Agent：针对库存或供应问题生成应对策略
        :param context: 包含以下字段：
                        - stock_issue: 库存问题描述（必填）
                        - ceo_goal: CEO 战略目标（可选）
                        - sku_data: 具体 SKU 库存数据（可选，如 JSON）
                        - lead_time: 当前采购/生产周期（可选）
                        - supplier_status: 供应商状态（可选，如 '正常', '延迟'）
                        - instruction: 输出格式或决策偏好（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        stock_issue = context.get("stock_issue", "")
        ceo_goal = context.get("ceo_goal", "").strip() or self.config.get("ceo_goal", "无明确战略目标")
        sku_data = context.get("sku_data", "无详细数据")
        lead_time = context.get("lead_time", "未知")
        supplier_status = context.get("supplier_status", "正常")
        instruction = context.get("instruction", "提供可执行的补货或调拨建议，评估风险与成本")

        # === 2. 参数校验（软校验）===
        if not isinstance(stock_issue, str):
            error_msg = f"SupplyChainAgent.run() 参数 'stock_issue' 必须是字符串，但得到: {type(stock_issue)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not stock_issue.strip():
            logger.warning("stock_issue 为空，使用默认问题")
            stock_issue = "部分热销SKU库存低于安全线"

        clean_issue = stock_issue.strip()

        # === 3. 脱敏日志记录 ===
        log_issue = self._truncate(clean_issue, max_len=80)
        self.logger.info(f"SupplyChainAgent 开始分析库存问题: {log_issue}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "stock_issue": clean_issue,
            "ceo_goal": ceo_goal,
            "sku_data": sku_data,
            "lead_time": lead_time,
            "supplier_status": supplier_status,
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("SupplyChainAgent 成功生成供应链应对方案")
            return {
                "status": "success",
                "output": result,
                "supply_chain_plan": result  # 可用于后续采购系统对接或预警通知
            }
        except Exception as e:
            self.logger.error(f"SupplyChainAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
