# engine/task_dispatcher.py

from typing import List, Dict, Any
from agents.base_agent import BaseAgent
import logging
import time
from config.agent_mapping import AGENT_MAPPING, TASK_TO_AGENT
from engine.event_bus import EventBus

logger = logging.getLogger("Engine.TaskDispatcher")


class TaskDispatcher:
    def __init__(self, agents: Dict[str, BaseAgent], trace_id: str = None):
        self.agents = agents
        self.trace_id = trace_id
        self.event_bus = EventBus()  # 或传入共享 EventBus
        self.logger = logging.getLogger("Engine.TaskDispatcher")
        self.logger.info("TaskDispatcher 初始化完成，共加载 %d 个 Agent", len(agents))

    def dispatch(self, initiatives: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        动态分发任务给对应的 Agent
        :param initiatives: 任务列表，来自 PlannerAgent 或 CEOAgent
        :return: 所有任务的执行结果（结构化）
        """
        results = []

        for idx, task in enumerate(initiatives):
            task_id = task.get("task_id", f"task_{idx}")
            task_name = task.get("task", "").strip()
            assigned_to = task.get("assigned_to", "").strip()
            instruction = task.get("instruction", "").strip()
            expected_output = task.get("expected_output", "").strip()

            # === 1. 必要字段校验 ===
            if not task_name:
                self.logger.warning(f"任务 [{task_id}] 缺少 'task' 字段，跳过")
                results.append({
                    "task_id": task_id,
                    "task": "未知任务",
                    "status": "failed",
                    "error": "缺少 'task' 字段",
                    "agent": None
                })
                continue

            # 日志脱敏
            log_task = self._truncate(task_name, 60)
            self.logger.info(f"处理任务 [{task_id}]: '{log_task}' → 分配给: {assigned_to}")

            # === 2. 映射 Agent ===
            agent_key = self._map_to_agent(assigned_to, task_name)
            if not agent_key:
                error_msg = f"未找到可执行此任务的 Agent (assigned_to: {assigned_to}, task: {log_task})"
                self.logger.error(error_msg)
                results.append({
                    "task_id": task_id,
                    "task": task_name,
                    "status": "failed",
                    "error": error_msg,
                    "agent": None
                })
                continue

            if agent_key not in self.agents:
                error_msg = f"Agent '{agent_key}' 未注册，请检查 agent_mapping 或初始化"
                self.logger.error(error_msg)
                results.append({
                    "task_id": task_id,
                    "task": task_name,
                    "status": "failed",
                    "error": error_msg,
                    "agent": agent_key
                })
                continue

            # === 3. 构造标准化 context（统一输入）===
            context = {
                # 核心任务信息
                "task": task_name,
                "instruction": instruction,
                "expected_output": expected_output,
                "priority": task.get("priority"),
                "depends_on": task.get("depends_on"),
                "deadline": task.get("deadline"),

                # 业务上下文（通用）
                "ceo_goal": task.get("ceo_goal") or self._extract_goal_from_instruction(instruction),
                "business_unit": task.get("business_unit", "通用"),

                # 兼容旧字段（避免 Agent 报错）
                "user_request": instruction or task_name,
                "original_task": task,  # 完整上下文，供高级 Agent 使用

                # 按任务类型注入字段（可被 Agent 忽略）
                **self._extract_task_specific_fields(task)
            }

            # === 4. 执行 Agent（带异常捕获）===
            start_time = time.time()
            try:
                agent = self.agents[agent_key]
                self.logger.debug(f"[{task_id}] 调用 Agent: {agent_key}")
                print(f"任务 [{task_id}]: '{log_task}' → 分配给: {assigned_to}, 执行前, context: {context}")
                # 执行（假设所有 Agent 已改造为返回 dict）
                raw_output = agent.run(context)

                # ✅ 容错：即使 Agent 内部失败，也返回结构化结果
                if isinstance(raw_output, dict):
                    status = raw_output.get("status", "unknown")
                    error = raw_output.get("error")
                    output = raw_output.get("output")
                else:
                    # 兜底：旧式 Agent 返回 str
                    status = "success"
                    error = None
                    output = raw_output

                execution_time = round(time.time() - start_time, 2)
                self.logger.info(f"[{task_id}] {agent_key} 执行成功 (耗时: {execution_time}s)")

                result_item = {
                    "task_id": task_id,
                    "task": task_name,
                    "agent": agent_key,
                    "status": status,
                    "result": raw_output,
                    "execution_time": execution_time,
                    "input_context_summary": {
                        "task": self._truncate(task_name, 50),
                        "instruction": self._truncate(instruction, 50),
                        "ceo_goal": self._truncate(context["ceo_goal"], 40)
                    }
                }
                results.append(result_item)

            except Exception as e:
                execution_time = round(time.time() - start_time, 2)
                error_msg = str(e)
                self.logger.error(f"[{task_id}] Agent {agent_key} 执行失败: {error_msg}", exc_info=True)

                results.append({
                    "task_id": task_id,
                    "task": task_name,
                    "agent": agent_key,
                    "status": "failed",
                    "error": error_msg,
                    "execution_time": execution_time,
                    "result": None
                })

        return results

    def _extract_goal_from_instruction(self, instruction: str) -> str:
        """从 instruction 中提取 CEO 目标（简单启发式）"""
        keywords = ["目标", "达成", "实现", "提升", "增长"]
        for kw in keywords:
            if kw in instruction:
                return instruction.split(kw, 1)[1].strip("：:。")
        return "无明确目标"

    def _extract_task_specific_fields(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """提取任务类型相关字段，便于 Agent 使用"""
        fields = {}

        # 库存/供应链类
        if any(kw in task.get("task", "") for kw in ["库存", "补货", "缺货", "供应链"]):
            fields.update({
                "stock_issue": task.get("analysis", task.get("task")),
                "sku_data": task.get("sku_data"),
                "lead_time": task.get("lead_time"),
                "supplier_status": task.get("supplier_status")
            })

        # 技术/运维类
        elif any(kw in task.get("task", "") for kw in ["系统", "高并发", "延迟", "技术", "运维"]):
            fields.update({
                "tech_risk": task.get("analysis", task.get("task")),
                "system_metrics": task.get("system_metrics"),
                "impact_level": task.get("impact_level", "中")
            })

        # 用户洞察类
        elif any(kw in task.get("task", "") for kw in ["用户", "洞察", "心理", "行为", "画像"]):
            fields.update({
                "user_data": task.get("user_data"),
                "segment": task.get("segment"),
                "source": task.get("source")
            })

        return fields

    def _map_to_agent(self, assigned_to: str, task: str) -> str:
        """
        根据 assigned_to 或 task 关键词映射到 Agent
        支持精确匹配 + 模糊关键词匹配
        """
        # 1. 精确匹配 assigned_to
        if assigned_to in AGENT_MAPPING:
            return AGENT_MAPPING[assigned_to]

        # 2. 模糊匹配 task 内容
        lower_text = (task + " " + assigned_to).lower()
        matched_agents = []

        for keyword, agent in TASK_TO_AGENT.items():
            if keyword.lower() in lower_text:
                matched_agents.append((keyword, agent))

        # 按关键词长度排序，优先匹配更具体的
        if matched_agents:
            matched_agents.sort(key=lambda x: len(x[0]), reverse=True)
            return matched_agents[0][1]

        return None

    def _truncate(self, text: str, max_len: int) -> str:
        """安全截断字符串，防止日志爆炸"""
        if not isinstance(text, str):
            text = str(text)
        if len(text) <= max_len:
            return text
        return text[:max_len - 3] + "..."
