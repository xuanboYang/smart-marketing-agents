# agents/cmo.py
from deprecated import deprecated

from .base_agent import BaseAgent
import logging

# 创建专属 logger
logger = logging.getLogger("Agent.CMO")


@deprecated(version='1.0', reason="无效，暂停使用。")
class CMOAgent(BaseAgent):
    def __init__(self, config: dict):
        super().__init__("prompts/cmo.yaml", config)
        self.logger = logging.getLogger("Agent.CMO")
        self.logger.info("CMOAgent 初始化完成")

    def run(self, input_data: dict) -> str:
        """
        执行 CMO 任务
        :param input_data: 包含 ceo_goal 等信息
        :return: JSON 格式的营销计划字符串
        """
        # ✅ 输入验证
        if not isinstance(input_data, dict):
            error_msg = f"CMOAgent.run() 接收的 input_data 必须是 dict，但得到: {type(input_data)}"
            logger.error(error_msg)
            raise TypeError(error_msg)

        ceo_goal = input_data.get("ceo_goal")
        if not ceo_goal:
            logger.warning("CMOAgent.run() 缺少 'ceo_goal' 字段，使用默认目标")
            ceo_goal = "提升品牌影响力和用户增长"

        # ✅ 记录执行日志
        self.logger.info(f"CMOAgent 开始执行，目标: {ceo_goal}")

        try:
            print(f"input_data: {input_data}")
            # ✅ 调用父类 execute
            result = self.execute(input_data)
            self.logger.info("CMOAgent 执行成功")
            return result

        except Exception as e:
            self.logger.error(f"CMOAgent 执行失败: {str(e)}", exc_info=True)
            raise
