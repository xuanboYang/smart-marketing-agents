# core/event_bus.py
from typing import Callable, Dict, Any, List
import logging
import copy

# 创建专属 logger
logger = logging.getLogger("Core.EventBus")


class EventBus:
    def __init__(self):
        self._listeners: Dict[str, List[Callable]] = {}
        self._frozen = False  # 可选：防止运行时随意修改
        logger.info("EventBus 初始化完成")

    def subscribe(self, event_type: str, callback: Callable) -> None:
        """
        订阅某个事件类型
        :param event_type: 事件类型，如 "user_signed_up"
        :param callback: 回调函数，接受一个 data 参数
        """
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError(f"事件类型必须是非空字符串，但得到: {event_type}")

        if not callable(callback):
            raise TypeError(f"回调必须是可调用对象，但得到: {type(callback)}")

        event_type = event_type.strip()

        if event_type not in self._listeners:
            self._listeners[event_type] = []

        if callback in self._listeners[event_type]:
            logger.debug(f"重复订阅被忽略 | 事件: {event_type}")
            return

        self._listeners[event_type].append(callback)
        logger.debug(f"订阅成功 | 事件: {event_type} | 监听器数量: {len(self._listeners[event_type])}")

    def unsubscribe(self, event_type: str, callback: Callable) -> bool:
        """
        取消订阅
        :param event_type: 事件类型
        :param callback: 要移除的回调
        :return: 是否成功移除
        """
        event_type = event_type.strip()
        if event_type in self._listeners and callback in self._listeners[event_type]:
            self._listeners[event_type].remove(callback)
            logger.debug(f"取消订阅成功 | 事件: {event_type}")
            return True
        return False

    def publish(self, event_type: str, data: Any = None) -> None:
        """
        发布事件
        :param event_type: 事件类型
        :param data: 传递的数据
        """
        if not isinstance(event_type, str) or not event_type.strip():
            logger.warning(f"发布失败：事件类型无效 | 值: {event_type}")
            return

        event_type = event_type.strip()

        callbacks = self._listeners.get(event_type, [])
        if not callbacks:
            logger.debug(f"无监听器 | 事件: {event_type}")
            return

        # ✅ 安全拷贝，防止回调中修改列表
        callbacks = copy.copy(callbacks)

        logger.info(
            f"发布事件 | 事件: {event_type} | 数据: {self._safe_data_repr(data)} | 监听器数量: {len(callbacks)}")

        for i, cb in enumerate(callbacks):
            try:
                cb(data)
                logger.debug(f"监听器执行成功 | 事件: {event_type} | 第 {i + 1} 个")
            except Exception as e:
                logger.error(
                    f"监听器执行失败 | 事件: {event_type} | "
                    f"回调: {self._safe_callback_repr(cb)} | "
                    f"错误: {str(e)}",
                    exc_info=True  # 输出堆栈
                )
                # ❗ 继续执行其他监听器，不中断

    def _safe_data_repr(self, data: Any) -> str:
        """安全地表示数据，避免日志过大或出错"""
        try:
            data_str = str(data)
            return (data_str[:100] + "...") if len(data_str) > 100 else data_str
        except:
            return "<无法序列化>"

    def _safe_callback_repr(self, cb: Callable) -> str:
        """安全地表示回调函数"""
        try:
            return f"{cb.__qualname__}@{hex(id(cb))}"
        except:
            return f"{str(cb)}@{hex(id(cb))}"

    def list_subscribers(self, event_type: str = None) -> Dict[str, List[str]]:
        """
        调试用：列出所有订阅者
        :param event_type: 可选，只列出某类事件
        :return: 事件 -> 回调名列表 的字典
        """
        result = {}
        types = [event_type] if event_type else self._listeners.keys()

        for et in types:
            et = et.strip()
            if et in self._listeners:
                result[et] = [
                    self._safe_callback_repr(cb)
                    for cb in self._listeners[et]
                ]
        return result
