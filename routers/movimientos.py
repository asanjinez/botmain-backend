from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload
from pydantic import BaseModel
from database import get_db
from models import Movimiento
from schemas import MovimientoResponse

router = APIRouter(prefix="/movimientos", tags=["movimientos"])


class MovimientoPaginatedResponse(BaseModel):
    items: list[MovimientoResponse]
    total: int
    page: int
    page_size: int


@router.get("", response_model=MovimientoPaginatedResponse)
def listar_movimientos(
    producto_id: int | None = None,
    tipo: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Movimiento).options(joinedload(Movimiento.producto))
    if producto_id:
        query = query.filter(Movimiento.producto_id == producto_id)
    if tipo:
        query = query.filter(Movimiento.tipo == tipo)

    query = query.order_by(Movimiento.fecha.desc())
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return {
        "items": [
            MovimientoResponse(
                id=m.id,
                producto_id=m.producto_id,
                producto_nombre=m.producto.nombre if m.producto else "Producto eliminado",
                tipo=m.tipo,
                cantidad=m.cantidad,
                notas=m.notas,
                fecha=m.fecha,
            )
            for m in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }
