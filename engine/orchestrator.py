# engine/orchestrator.py
from agents import (
    CEOAgent, CMOAgent, CFOAgent, OperationsAgent, DataAnalystAgent, SupplyChainAgent,
    TechOpsAgent, ProductManagerAgent, UserInsightAgent, ContentCreatorAgent, PlannerAgent,
    AdOptimizerAgent, SocialMediaAgent, GrowthHackerAgent, CustomerServiceAgent
)
from engine.event_bus import EventBus
import json
import logging
import time
import uuid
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
        self.state = {
            "current_phase": "idle",
            "start_time": time.time(),
            "trace_id": None
        }

        self._register_agents()
        self._bind_events()
        logger.info("MarketingOrchestrator 初始化完成")

    def _register_agents(self):
        """注册所有 Agent"""
        self.agents = {
            "CEO": CEOAgent(self.config),
            "CMO": CMOAgent(self.config),
            "CFO": CFOAgent(self.config),
            "UserInsight": UserInsightAgent(self.config),
            "ContentCreator": ContentCreatorAgent(self.config),
            "AdOptimizer": AdOptimizerAgent(self.config),
            "SocialMedia": SocialMediaAgent(self.config),
            "GrowthHacker": GrowthHackerAgent(self.config),
            "CustomerService": CustomerServiceAgent(self.config),
            "Operations": OperationsAgent(self.config),
            "DataAnalyst": DataAnalystAgent(self.config),
            "SupplyChain": SupplyChainAgent(self.config),
            "TechOps": TechOpsAgent(self.config),
            "ProductManager": ProductManagerAgent(self.config),
            "Planner": PlannerAgent(self.config),
        }
        logger.info(f"已注册 {len(self.agents)} 个 Agent")

    def _bind_events(self):
        """绑定事件监听"""
        self.event_bus.subscribe("CEO_DONE", self.on_ceo_done)
        self.event_bus.subscribe("PLAN_DONE", self.on_plan_done)
        logger.info("事件监听绑定完成")
        logger.debug("监听事件: CEO_DONE → on_ceo_done, PLAN_DONE → on_plan_done")

    def run(self, user_input: str):
        """启动流程"""
        trace_id = str(uuid.uuid4())
        self.state.update({
            "trace_id": trace_id,
            "start_time": time.time(),
            "current_phase": "ceo"
        })

        logger.info(f"启动营销决策流程 | trace_id: {trace_id}")
        self.results["user_input"] = user_input
        self.results["trace_id"] = trace_id

        try:
            ceo_result = self.agents["CEO"].run({"user_input": user_input, "trace_id": trace_id})
            self.results["CEO_raw"] = ceo_result
            logger.info(f"CEO 生成战略完成 | trace_id: {trace_id}")

            # ✅ 使用标准事件结构
            self.event_bus.publish(
                event_type="CEO_DONE",
                data={"result": ceo_result},
                metadata={"source": "Orchestrator", "agent": "CEO", "trace_id": trace_id}
            )
        except Exception as e:
            logger.error(f"CEO 执行失败: {str(e)}", exc_info=True)
            self.state["current_phase"] = "error"
            print("❌ 流程启动失败")

    def on_ceo_done(self, event: Dict[str, Any]):
        """CEO 完成后，启动 Planner"""
        print(f"on_ceo_done, event: {event}")
        trace_id = event["trace_id"]
        logger.info(f"收到 CEO_DONE 事件 | trace_id: {trace_id}")
        self.state["current_phase"] = "planning"

        try:
            result = event["data"]["result"]["output"]
            print(f"on_ceo_done, result: {result}")
            data = safe_extract_json(result)
            goal = data.get("strategic_goal", "未知目标")
            analysis = data.get("ceo_analysis", "无分析")

            self.results["CEO"] = {"goal": goal, "analysis": analysis}
            logger.info(f"解析 CEO 战略: {goal} | trace_id: {trace_id}")
        except Exception as e:
            logger.error(f"解析 CEO 输出失败: {str(e)} | trace_id: {trace_id}")
            goal = "无法解析的目标"
            analysis = ""

        # 启动 Planner
        try:
            planner_context = {
                "ceo_goal": goal,
                "ceo_analysis": analysis,
                "trace_id": trace_id
            }
            plan_result = self.agents["Planner"].run(planner_context)
            self.results["Planner"] = plan_result
            logger.info(f"PlannerAgent 成功生成执行计划 | trace_id: {trace_id}")

            self.event_bus.publish(
                event_type="PLAN_DONE",
                data={"plan": plan_result},
                metadata={"source": "Orchestrator", "agent": "Planner", "trace_id": trace_id}
            )
        except Exception as e:
            logger.error(f"PlannerAgent 执行失败: {str(e)}", exc_info=True)
            print("❌ 规划失败")
            self.state["current_phase"] = "error"

    def on_plan_done(self, event: Dict[str, Any]):
        """Planner 完成后，分发任务"""
        print(f"on_plan_done, event: {event}")
        trace_id = event["trace_id"]
        logger.info(f"收到 PLAN_DONE 事件，启动 TaskDispatcher | trace_id: {trace_id}")
        self.state["current_phase"] = "executing"

        try:
            result = event["data"]["plan"]["output"]
            print(f"on_plan_done, result: {result}")
            plan_data = safe_extract_json(result)
            print(f"on_plan_done, plan_data: {plan_data}")
            initiatives = plan_data.get("execution_plan", [])
            if not initiatives:
                logger.warning(f"执行计划为空 | trace_id: {trace_id}")
                print("⚠️ 执行计划为空")
                return

            dispatcher = TaskDispatcher(self.agents, trace_id=trace_id)
            execution_results = dispatcher.dispatch(initiatives)

            self.results["Execution"] = execution_results
            self.state["current_phase"] = "done"
            duration = time.time() - self.state["start_time"]
            logger.info(f"所有任务执行完成 | trace_id: {trace_id} | 耗时: {duration:.2f}s")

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
            self.state["current_phase"] = "error"

    def get_summary(self) -> Dict[str, Any]:
        """返回结构化结果摘要"""
        return {
            "trace_id": self.state.get("trace_id"),
            "duration": time.time() - self.state.get("start_time", 0),
            "status": self.state["current_phase"],
            "phases": {
                "ceo_goal": self.results.get("CEO", {}).get("goal"),
                "plan_count": len(self.results.get("Planner", {}).get("execution_plan", [])),
                "tasks_executed": len(self.results.get("Execution", [])),
            }
        }
