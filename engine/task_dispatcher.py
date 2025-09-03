# engine/task_dispatcher.py

from typing import List, Dict, Any
from agents.base_agent import BaseAgent
import logging

logger = logging.getLogger("Engine.TaskDispatcher")


class TaskDispatcher:
    def __init__(self, agents: Dict[str, BaseAgent]):
        self.agents = agents
        self.logger = logging.getLogger("Engine.TaskDispatcher")
        self.logger.info("TaskDispatcher 初始化完成，共加载 %d 个 Agent", len(agents))

    def dispatch(self, initiatives: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        动态分发任务给对应的 Agent
        :param initiatives: 任务列表，来自 PlannerAgent 或 CEOAgent
        :return: 所有任务的执行结果
        """
        results = []

        for idx, task in enumerate(initiatives):
            task_name = task.get("task", "").strip()
            assigned_to = task.get("assigned_to", "").strip()
            instruction = task.get("instruction", "").strip()
            expected_output = task.get("expected_output", "").strip()

            if not task_name:
                self.logger.warning(f"任务 {idx + 1} 缺少 'task' 字段，跳过")
                results.append({
                    "task_id": task.get("task_id"),
                    "task": "未知任务",
                    "status": "failed",
                    "error": "缺少 'task' 字段"
                })
                continue

            log_task = task_name if len(task_name) <= 60 else task_name[:57] + "..."
            self.logger.info(f"处理任务 [{idx + 1}]: '{log_task}' → 分配给: {assigned_to}")

            # 步骤1：映射 Agent
            agent_key = self._map_to_agent(assigned_to, task_name)
            if not agent_key:
                error_msg = f"未找到可执行此任务的 Agent (assigned_to: {assigned_to}, task: {task_name})"
                self.logger.error(error_msg)
                results.append({
                    "task_id": task.get("task_id"),
                    "task": task_name,
                    "status": "failed",
                    "error": error_msg
                })
                continue

            if agent_key not in self.agents:
                error_msg = f"Agent '{agent_key}' 未注册"
                self.logger.error(error_msg)
                results.append({
                    "task_id": task.get("task_id"),
                    "task": task_name,
                    "status": "failed",
                    "error": error_msg
                })
                continue

            # 步骤2：构造标准化 context
            # 所有 Agent 统一接收 dict 形式的 context
            context = {
                "task": task_name,
                "instruction": instruction,
                "expected_output": expected_output,
                "assigned_to": assigned_to,
                "priority": task.get("priority"),
                "depends_on": task.get("depends_on"),
                # 保留原始 task 作为上下文
                "original_task": task,
                # 兼容字段（适配旧 Agent）
                "user_request": instruction or task_name,
                "ceo_goal": task.get("ceo_goal") or instruction,
                "product_issue": task.get("product_issue"),
                "analysis": task.get("analysis"),
                # 可扩展
                # **{k: v for k, v in task.items() if k not in context}
            }

            # 步骤3：调用 Agent
            try:
                agent = self.agents[agent_key]
                self.logger.debug(f"调用 Agent: {agent_key}, 输入 context: {context}")
                output = agent.run(context)  # 所有 Agent 必须支持 dict 输入

                result_item = {
                    "task_id": task.get("task_id"),
                    "task": task_name,
                    "agent": agent_key,
                    "status": "success",
                    "result": output
                }
                results.append(result_item)
                self.logger.info(f"任务 [{idx + 1}] 由 {agent_key} 成功执行")

            except Exception as e:
                error_msg = str(e)
                self.logger.error(f"Agent {agent_key} 执行任务失败: {error_msg}", exc_info=True)
                results.append({
                    "task_id": task.get("task_id"),
                    "task": task_name,
                    "agent": agent_key,
                    "status": "failed",
                    "error": error_msg
                })

        return results

    def _map_to_agent(self, assigned_to: str, task: str) -> str:
        """
        根据 assigned_to 或 task 关键词映射到 Agent
        """
        from config.agent_mapping import AGENT_MAPPING, TASK_TO_AGENT

        # 优先使用 assigned_to（精确匹配）
        if assigned_to in AGENT_MAPPING:
            return AGENT_MAPPING[assigned_to]

        # 兜底：根据任务关键词匹配
        for keyword, agent in TASK_TO_AGENT.items():
            if keyword.lower() in (task.lower() + " " + assigned_to.lower()):
                return agent

        return None
