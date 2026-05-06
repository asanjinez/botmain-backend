import asyncio
import json
from collections.abc import AsyncGenerator


class SSEManager:
    def __init__(self) -> None:
        self._queues: list[asyncio.Queue] = []

    def connect(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue()
        self._queues.append(q)
        return q

    def disconnect(self, q: asyncio.Queue) -> None:
        self._queues.remove(q)

    async def broadcast(self, event: str, data: dict) -> None:
        payload = f"event: {event}\ndata: {json.dumps(data)}\n\n"
        for q in self._queues:
            await q.put(payload)

    async def stream(self, q: asyncio.Queue) -> AsyncGenerator[str, None]:
        try:
            while True:
                message = await q.get()
                yield message
        except asyncio.CancelledError:
            pass


sse_manager = SSEManager()
