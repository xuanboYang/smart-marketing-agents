# agents/social_media.py

from .base_agent import BaseAgent
import logging
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Agent.SocialMedia")


class SocialMediaAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__(prompt_path="prompts/social_media.yaml", config=config)
        self.logger = logging.getLogger("Agent.SocialMedia")
        self.logger.info("SocialMediaAgent 初始化完成")

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        社交媒体 Agent：根据任务生成内容或传播策略
        :param context: 包含以下字段：
                        - task: 核心任务描述（必填）
                        - platform: 发布平台（可选，如 '小红书', '微博', '抖音'）
                        - tone: 语气风格（可选，如 '活泼', '专业', '幽默'）
                        - target_audience: 目标用户画像（可选）
                        - instruction: 输出格式或附加要求（可选）
        :return: 结构化结果
        """
        # === 1. 提取参数 ===
        task = context.get("task", "")
        platform = context.get("platform", "通用平台")
        tone = context.get("tone", "自然流畅")
        target_audience = context.get("target_audience", "泛用户")
        instruction = context.get("instruction", "输出高质量内容，适合直接发布")

        # === 2. 参数校验（软校验）===
        if not isinstance(task, str):
            error_msg = f"SocialMediaAgent.run() 参数 'task' 必须是字符串，但得到: {type(task)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "error": error_msg,
                "output": None
            }

        if not task.strip():
            logger.warning("task 为空，使用默认任务")
            task = "为618大促写一条微博宣传文案，突出限时优惠"

        clean_task = task.strip()

        # === 3. 脱敏日志记录 ===
        log_task = self._truncate(clean_task, max_len=80)
        self.logger.info(f"SocialMediaAgent 开始执行任务: {log_task} | 平台: {platform}")

        # === 4. 构造 LLM 输入 ===
        input_data = {
            "task": clean_task,
            "platform": platform,
            "tone": tone,
            "target_audience": target_audience,
            "instruction": instruction
        }

        # === 5. 调用 LLM 执行 ===
        try:
            result = self.execute_llm_chain(input_data)
            self.logger.info("SocialMediaAgent 成功生成社交媒体内容")
            return {
                "status": "success",
                "output": result,
                "social_content": result  # 可用于后续审核、发布或 A/B 测试
            }
        except Exception as e:
            self.logger.error(f"SocialMediaAgent 执行失败: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "output": None
            }
