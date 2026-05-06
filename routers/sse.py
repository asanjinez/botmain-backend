from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from services.sse_manager import sse_manager

router = APIRouter(tags=["sse"])


@router.get("/sse")
async def sse_endpoint():
    q = sse_manager.connect()

    async def event_stream():
        try:
            async for message in sse_manager.stream(q):
                yield message
        finally:
            sse_manager.disconnect(q)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
