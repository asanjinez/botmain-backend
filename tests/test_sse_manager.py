import asyncio
import pytest
from services.sse_manager import SSEManager


@pytest.mark.asyncio
async def test_broadcast_llega_a_clientes():
    manager = SSEManager()
    q = manager.connect()
    await manager.broadcast("low_stock", {"producto_id": 1, "nombre": "X", "stock": 2, "stock_minimo": 10})
    msg = q.get_nowait()
    assert "low_stock" in msg
    assert '"producto_id": 1' in msg


@pytest.mark.asyncio
async def test_disconnect_elimina_cliente():
    manager = SSEManager()
    q = manager.connect()
    manager.disconnect(q)
    assert len(manager._queues) == 0
