from sqlalchemy.orm import Session
from fastapi import HTTPException
from models import Producto, Movimiento
from services.sse_manager import sse_manager


class InventoryService:
    @staticmethod
    async def apply_movement(
        db: Session,
        producto_id: int,
        tipo: str,
        cantidad: int,
        notas: str | None,
    ) -> Movimiento:
        producto = db.get(Producto, producto_id)
        if not producto:
            raise HTTPException(status_code=404, detail="Producto no encontrado")

        if tipo == "salida" and producto.stock - cantidad < 0:
            raise HTTPException(
                status_code=422,
                detail=f"Stock insuficiente. Disponible: {producto.stock}",
            )

        was_below_minimum = producto.stock < producto.stock_minimo

        if tipo == "entrada":
            producto.stock += cantidad
        else:
            producto.stock -= cantidad

        movimiento = Movimiento(
            producto_id=producto_id,
            tipo=tipo,
            cantidad=cantidad,
            notas=notas,
        )
        db.add(movimiento)
        db.commit()
        db.refresh(producto)
        db.refresh(movimiento)

        crossed_threshold = not was_below_minimum and producto.stock < producto.stock_minimo
        if crossed_threshold:
            await sse_manager.broadcast("low_stock", {
                "producto_id": producto.id,
                "nombre": producto.nombre,
                "stock": producto.stock,
                "stock_minimo": producto.stock_minimo,
            })

        return movimiento
