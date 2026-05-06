from datetime import datetime
from pydantic import BaseModel, field_validator
from typing import Literal


class ProductoBase(BaseModel):
    nombre: str
    codigo: str
    descripcion: str | None = None
    precio: float
    stock: int
    stock_minimo: int

    @field_validator("precio")
    @classmethod
    def precio_no_negativo(cls, v: float) -> float:
        if v < 0:
            raise ValueError("precio debe ser >= 0")
        return v

    @field_validator("stock", "stock_minimo")
    @classmethod
    def entero_no_negativo(cls, v: int) -> int:
        if v < 0:
            raise ValueError("debe ser >= 0")
        return v


class ProductoCreate(ProductoBase):
    pass


class ProductoUpdate(ProductoBase):
    pass


class ProductoResponse(ProductoBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MovimientoCreate(BaseModel):
    producto_id: int
    tipo: Literal["entrada", "salida"]
    cantidad: int
    notas: str | None = None

    @field_validator("cantidad")
    @classmethod
    def cantidad_positiva(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("cantidad debe ser > 0")
        return v


class MovimientoResponse(BaseModel):
    id: int
    producto_id: int
    producto_nombre: str
    tipo: str
    cantidad: int
    notas: str | None
    fecha: datetime

    model_config = {"from_attributes": True}


class InventarioResponse(BaseModel):
    movimiento: MovimientoResponse
    producto: ProductoResponse


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
