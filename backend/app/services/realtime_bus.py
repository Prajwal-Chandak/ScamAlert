"""Lightweight async pub/sub event bus for Server-Sent Events (SSE) real-time web updates."""

import asyncio
from datetime import datetime, timezone
import json
from typing import Any, AsyncGenerator, Dict, List

_subscribers: List[asyncio.Queue] = []


async def publish_event(event_type: str, payload: Dict[str, Any]) -> None:
    """Broadcast a real-time event to all connected SSE clients without blocking."""
    envelope = {
        "type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": payload,
    }
    dead_queues: List[asyncio.Queue] = []
    for q in list(_subscribers):
        try:
            if q.full():
                try:
                    q.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            q.put_nowait(envelope)
        except Exception:
            dead_queues.append(q)

    for dq in dead_queues:
        if dq in _subscribers:
            _subscribers.remove(dq)


async def subscribe_sse() -> AsyncGenerator[str, None]:
    """Yield formatted SSE messages with periodic keep-alive heartbeats."""
    queue: asyncio.Queue = asyncio.Queue(maxsize=50)
    _subscribers.append(queue)
    try:
        # Initial handshake event
        init_payload = json.dumps({
            "type": "connected",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": {"status": "STREAM_ACTIVE"},
        })
        yield f"event: connected\ndata: {init_payload}\n\n"

        while True:
            try:
                msg = await asyncio.wait_for(queue.get(), timeout=20.0)
                encoded = json.dumps(msg, default=str)
                yield f"event: {msg['type']}\ndata: {encoded}\n\n"
            except asyncio.TimeoutError:
                yield f": heartbeat {datetime.now(timezone.utc).isoformat()}\n\n"
    finally:
        if queue in _subscribers:
            _subscribers.remove(queue)
