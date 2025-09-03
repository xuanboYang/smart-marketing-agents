# agents/base_agent.py

from langchain_community.chat_models import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import Runnable
from typing import Any, Dict  # , Optional
import yaml
import logging

# 配置日志（保持不变）
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler("logs/smart_marketing.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BaseAgent:
    def __init__(self, prompt_path: str, config: dict):
        self.config = config
        self.logger = logging.getLogger(f"Agent.{self.__class__.__name__}")

        # 加载提示词模板
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                self.prompt_data = yaml.safe_load(f)
            self.logger.info(f"成功加载提示词模板: {prompt_path}")
        except Exception as e:
            self.logger.error(f"加载提示词模板失败: {prompt_path}, 错误: {e}")
            raise

        # 初始化 LLM
        llm_config = self.config['llm']
        self.llm = ChatOpenAI(
            model_name=llm_config['model_name'],
            api_key=llm_config['api_key'],
            base_url=llm_config['base_url'],
            temperature=llm_config.get('temperature', 0.7),
            timeout=llm_config.get('timeout', 300)
        )
        self.parser = StrOutputParser()

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        所有子类必须实现此方法，标准接口
        :param context: 包含任务上下文的字典
        :return: 结果字典，必须包含 'status' 字段
        """
        raise NotImplementedError("子类必须实现 run() 方法")

    def execute_llm_chain(self, input_data: Dict[str, Any], prompt_key: str = "prompt") -> str:
        """
        封装 LLM 调用逻辑，供子类使用
        :param input_data: 传给 prompt 的变量
        :param prompt_key: 使用 prompt_data 中的哪个模板（默认 'prompt'）
        :return: LLM 返回的字符串
        """
        try:
            self.logger.info(f"开始执行 Agent: {self.__class__.__name__}, 输入: {self._truncate(str(input_data))}")

            prompt_template = self.prompt_data.get(prompt_key)
            if not prompt_template:
                raise ValueError(f"提示词模板中缺少 '{prompt_key}' 字段")

            prompt = ChatPromptTemplate.from_template(prompt_template)
            chain: Runnable[Dict[str, Any], str] = prompt | self.llm | self.parser

            result = chain.invoke(input_data)

            self.logger.info(f"Agent 执行成功: {self.__class__.__name__}")
            return result

        except Exception as e:
            self.logger.error(f"Agent 执行失败: {self.__class__.__name__}, 错误: {str(e)}", exc_info=True)
            raise

    def _truncate(self, text: str, max_len: int = 200) -> str:
        """日志中截断长文本"""
        return text if len(text) <= max_len else text[:max_len - 3] + "..."
