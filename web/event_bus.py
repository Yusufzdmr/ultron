import threading
from queue import Queue, Full


class EventBus:
    """Thread-safe pub-sub for streaming events from the voice loop to WebSocket clients."""

    def __init__(self, max_queue_size: int = 200):
        self._lock = threading.Lock()
        self._subscribers: list[Queue] = []
        self._max_queue_size = max_queue_size
        self._history: list[dict] = []
        self._history_lock = threading.Lock()

    def subscribe(self) -> Queue:
        q: Queue = Queue(maxsize=self._max_queue_size)
        with self._lock:
            self._subscribers.append(q)
        with self._history_lock:
            for event in self._history:
                try:
                    q.put_nowait(event)
                except Full:
                    pass
        return q

    def unsubscribe(self, q: Queue) -> None:
        with self._lock:
            if q in self._subscribers:
                self._subscribers.remove(q)

    def emit(self, event_type: str, **data) -> None:
        event = {"type": event_type, **data}
        if event_type in ("transcript", "tool_call", "tool_result"):
            with self._history_lock:
                self._history.append(event)
                if len(self._history) > 200:
                    self._history = self._history[-200:]
        with self._lock:
            subs = list(self._subscribers)
        for q in subs:
            try:
                q.put_nowait(event)
            except Full:
                pass
