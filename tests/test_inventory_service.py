import pytest
from fastapi import HTTPException
from unittest.mock import AsyncMock, patch
from services.inventory_service import InventoryService


@pytest.mark.asyncio
async def test_entrada_aumenta_stock(db, producto_base):
    mov = await InventoryService.apply_movement(db, producto_base.id, "entrada", 50, None)
    db.refresh(producto_base)
    assert producto_base.stock == 150
    assert mov.cantidad == 50
    assert mov.tipo == "entrada"


@pytest.mark.asyncio
async def test_salida_reduce_stock(db, producto_base):
    mov = await InventoryService.apply_movement(db, producto_base.id, "salida", 30, "venta")
    db.refresh(producto_base)
    assert producto_base.stock == 70
    assert mov.notas == "venta"


@pytest.mark.asyncio
async def test_salida_stock_negativo_lanza_422(db, producto_base):
    with pytest.raises(HTTPException) as exc:
        await InventoryService.apply_movement(db, producto_base.id, "salida", 200, None)
    assert exc.value.status_code == 422


@pytest.mark.asyncio
async def test_producto_inexistente_lanza_404(db):
    with pytest.raises(HTTPException) as exc:
        await InventoryService.apply_movement(db, 9999, "entrada", 10, None)
    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_bajo_stock_emite_sse(db, producto_base):
    producto_base.stock = 25
    producto_base.stock_minimo = 20
    db.commit()
    with patch("services.inventory_service.sse_manager") as mock_sse:
        mock_sse.broadcast = AsyncMock()
        await InventoryService.apply_movement(db, producto_base.id, "salida", 10, None)
        mock_sse.broadcast.assert_called_once()
        args = mock_sse.broadcast.call_args
        assert args[0][0] == "low_stock"
        assert args[0][1]["producto_id"] == producto_base.id


@pytest.mark.asyncio
async def test_stock_sobre_minimo_no_emite_sse(db, producto_base):
    with patch("services.inventory_service.sse_manager") as mock_sse:
        mock_sse.broadcast = AsyncMock()
        await InventoryService.apply_movement(db, producto_base.id, "entrada", 50, None)
        mock_sse.broadcast.assert_not_called()
