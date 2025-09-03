# core/event_bus.py
from typing import Callable, Dict, Any, List, Union, Optional
import logging
import copy
import time
import uuid

# 创建专属 logger
logger = logging.getLogger("Core.EventBus")

# --- 类型定义 ---
EventType = str
Callback = Callable[[Dict[str, Any]], None]  # 统一使用 dict 形式的 event
AsyncCallback = Callable[[Dict[str, Any]], "Coroutine[Any, Any, None]"]  # 未来支持 async
Listener = Union[Callback, AsyncCallback]


class EventBus:
    def __init__(self, enable_async: bool = False):
        self._listeners: Dict[EventType, List[Listener]] = {}
        self._frozen = False
        self._enable_async = enable_async  # 未来扩展
        logger.info("EventBus 初始化完成 | async=%s", enable_async)

    def subscribe(self, event_type: EventType, callback: Listener) -> None:
        """
        订阅某个事件类型
        :param event_type: 事件类型，如 "task.completed"
        :param callback: 回调函数，接受一个 event dict 参数
        """
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError(f"事件类型必须是非空字符串，但得到: {event_type}")
        if not callable(callback):
            raise TypeError(f"回调必须是可调用对象，但得到: {type(callback)}")

        event_type = event_type.strip()

        if self._frozen:
            raise RuntimeError("EventBus 已冻结，禁止运行时订阅")

        if event_type not in self._listeners:
            self._listeners[event_type] = []

        if callback in self._listeners[event_type]:
            logger.debug(f"重复订阅被忽略 | 事件: {event_type}")
            return

        self._listeners[event_type].append(callback)
        logger.debug(f"订阅成功 | 事件: {event_type} | 监听器数量: {len(self._listeners[event_type])}")

    def unsubscribe(self, event_type: str, callback: Listener) -> bool:
        """取消订阅"""
        event_type = event_type.strip()
        if event_type in self._listeners and callback in self._listeners[event_type]:
            self._listeners[event_type].remove(callback)
            logger.debug(f"取消订阅成功 | 事件: {event_type}")
            return True
        return False

    def publish(self, event_type: EventType, data: Any = None, metadata: Dict[str, Any] = None) -> None:
        """
        发布事件
        :param event_type: 事件类型
        :param data: 业务数据
        :param metadata: 事件元数据（来源、时间、trace_id 等）
        """
        if not isinstance(event_type, str) or not event_type.strip():
            logger.warning(f"发布失败：事件类型无效 | 值: {event_type}")
            return

        event_type = event_type.strip()

        # === 构造标准化事件对象 ===
        event = {
            "event_type": event_type,
            "data": data,
            "metadata": metadata or {},
            "timestamp": time.time(),
            "trace_id": str(uuid.uuid4())
        }

        # 补全默认 metadata
        event["metadata"].setdefault("source", "unknown")
        event["metadata"].setdefault("component", "event_bus")

        callbacks = self._listeners.get(event_type, [])
        if not callbacks:
            logger.debug(f"无监听器 | 事件: {event_type}")
            return

        callbacks = copy.copy(callbacks)  # 安全拷贝

        log_data = self._safe_data_repr(event)
        logger.info(f"发布事件 | {log_data} | 监听器数量: {len(callbacks)}")

        # === 执行所有监听器（异常隔离）===
        for i, cb in enumerate(callbacks):
            try:
                cb(event)  # 所有监听器接收统一 event 结构
                logger.debug(f"监听器执行成功 | 事件: {event_type} | 第 {i + 1} 个 | trace_id: {event['trace_id']}")
            except Exception as e:
                logger.error(
                    f"监听器执行失败 | 事件: {event_type} | "
                    f"回调: {self._safe_callback_repr(cb)} | "
                    f"trace_id: {event['trace_id']} | "
                    f"错误: {str(e)}",
                    exc_info=True
                )
                # ❗ 继续执行其他监听器

    def _safe_data_repr(self, data: Any) -> str:
        """安全地表示数据"""
        try:
            data_str = str(data)
            return data_str
            # return (data_str[:150] + "...") if len(data_str) > 150 else data_str
        except:
            return "<无法序列化>"

    def _safe_callback_repr(self, cb: Listener) -> str:
        """安全地表示回调函数"""
        try:
            name = getattr(cb, "__qualname__", getattr(cb, "__name__", str(cb)))
            return f"{name}@{hex(id(cb))}"
        except:
            return f"{str(cb)}@{hex(id(cb))}"

    def list_subscribers(self, event_type: Optional[EventType] = None) -> Dict[EventType, List[str]]:
        """调试用：列出所有订阅者"""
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

    def freeze(self) -> None:
        """冻结 EventBus，禁止运行时修改订阅"""
        self._frozen = True
        logger.info("EventBus 已冻结")

    def clear(self) -> None:
        """清空所有监听器（测试用）"""
        self._listeners.clear()
        logger.info("EventBus 已清空")
