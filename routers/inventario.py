from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas import MovimientoCreate, InventarioResponse
from services.inventory_service import InventoryService

router = APIRouter(prefix="/inventario", tags=["inventario"])


@router.post("", response_model=InventarioResponse, status_code=201)
async def registrar_movimiento(payload: MovimientoCreate, db: Session = Depends(get_db)):
    movimiento = await InventoryService.apply_movement(
        db, payload.producto_id, payload.tipo, payload.cantidad, payload.notas
    )
    producto = movimiento.producto
    return {
        "movimiento": {
            "id": movimiento.id,
            "producto_id": movimiento.producto_id,
            "producto_nombre": producto.nombre,
            "tipo": movimiento.tipo,
            "cantidad": movimiento.cantidad,
            "notas": movimiento.notas,
            "fecha": movimiento.fecha,
        },
        "producto": producto,
    }
