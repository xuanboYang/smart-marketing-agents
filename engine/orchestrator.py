# engine/orchestrator.py

from agents import (
    CEOAgent, CMOAgent, CFOAgent, OperationsAgent, DataAnalystAgent, SupplyChainAgent,
    TechOpsAgent, ProductManagerAgent, UserInsightAgent, ContentCreatorAgent, PlannerAgent,
    AdOptimizerAgent, SocialMediaAgent, GrowthHackerAgent, CustomerServiceAgent
)
from engine.event_bus import EventBus
import json
import logging
from typing import Dict, Any
from .utils import safe_extract_json
from .task_dispatcher import TaskDispatcher

logger = logging.getLogger("Core.Orchestrator")


class MarketingOrchestrator:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.event_bus = EventBus()
        self.results = {}
        self.agents = {}

        # === 注册所有 Agent ===
        self._register_agents()

        # === 绑定事件 ===
        self._bind_events()

    def _register_agents(self):
        """注册所有可用的 Agent"""
        self.agents = {
            # 战略层
            "CEO": CEOAgent(self.config),
            "CMO": CMOAgent(self.config),
            "CFO": CFOAgent(self.config),

            # 执行层
            "UserInsight": UserInsightAgent(self.config),
            "ContentCreator": ContentCreatorAgent(self.config),
            "AdOptimizer": AdOptimizerAgent(self.config),
            "SocialMedia": SocialMediaAgent(self.config),
            "GrowthHacker": GrowthHackerAgent(self.config),
            "CustomerService": CustomerServiceAgent(self.config),
            "Operations": OperationsAgent(self.config),
            "DataAnalyst": DataAnalystAgent(self.config),

            # 风险与支撑层
            "SupplyChain": SupplyChainAgent(self.config),
            "TechOps": TechOpsAgent(self.config),

            # 扩展
            "ProductManager": ProductManagerAgent(self.config),

            #
            "Planner": PlannerAgent(self.config),  # 新增
        }
        logger.info(f"已注册 {len(self.agents)} 个 Agent")

    def _bind_events(self):
        """绑定事件监听"""
        self.event_bus.subscribe("CEO_DONE", self.on_ceo_done)
        self.event_bus.subscribe("PLAN_DONE", self.on_plan_done)
        logger.info("事件监听绑定完成")

    def run(self, user_input: str):
        """启动流程"""
        logger.info("启动营销决策流程")
        self.results["user_input"] = user_input

        try:
            # 启动 CEO
            ceo_result = self.agents["CEO"].run({"user_request": user_input})
            self.results["CEO"] = ceo_result
            logger.info(f"CEO 生成战略完成， ceo_result: {ceo_result}")
            self.event_bus.publish("CEO_DONE", ceo_result)
        except Exception as e:
            logger.error(f"CEO 执行失败: {str(e)}", exc_info=True)
            print("❌ 流程启动失败")

    def on_ceo_done(self, result: str):
        """CEO 完成后，启动 Planner"""
        logger.info("收到 CEO_DONE 事件，启动 PlannerAgent")
        try:
            print(f"on_ceo_done, begin, result: {result}")
            data = safe_extract_json(result)
            goal = data.get("strategic_goal", "未知目标")
            analysis = data.get("ceo_analysis", "无分析")

            self.results["CEO"] = {"goal": goal, "analysis": analysis}
            logger.info(f"解析 CEO 战略: {goal}")
        except Exception as e:
            logger.error(f"解析 CEO 输出失败: {str(e)}")
            goal = "无法解析的目标"
            analysis = ""

        # 启动 Planner
        try:
            planner_context = {"ceo_goal": goal, "ceo_analysis": analysis}
            plan_result = self.agents["Planner"].run(planner_context)
            self.results["Planner"] = plan_result
            logger.info("PlannerAgent 成功生成执行计划")
            self.event_bus.publish("PLAN_DONE", plan_result)
        except Exception as e:
            logger.error(f"PlannerAgent 执行失败: {str(e)}", exc_info=True)
            print("❌ 规划失败")

    def on_plan_done(self, plan_json: str):
        """Planner 完成后，分发任务"""
        logger.info(f"收到 PLAN_DONE 事件，启动 TaskDispatcher, plan_json: {plan_json}")
        try:
            plan_data = safe_extract_json(plan_json)
            initiatives = plan_data.get("execution_plan", [])
            if not initiatives:
                logger.warning("执行计划为空")
                print("⚠️ 执行计划为空")
                return

            # 创建 TaskDispatcher 并执行
            dispatcher = TaskDispatcher(self.agents)
            execution_results = dispatcher.dispatch(initiatives)

            self.results["Execution"] = execution_results
            logger.info("所有任务执行完成")
            print("\n" + "=" * 50)
            print("✅ 全流程执行完成！结果摘要：")
            for i, r in enumerate(execution_results):
                status = "✅" if r["status"] == "success" else "❌"
                task = r["task"][:40] + "..." if len(r["task"]) > 40 else r["task"]
                print(f"{status} [{i + 1}] {task}")
            print("=" * 50)
        except Exception as e:
            logger.error(f"任务分发失败: {str(e)}", exc_info=True)
            print("❌ 任务分发失败")
