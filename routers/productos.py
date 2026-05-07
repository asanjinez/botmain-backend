from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from database import get_db
from models import Producto
from schemas import ProductoCreate, ProductoUpdate, ProductoResponse


class ProductoPaginatedResponse(BaseModel):
    items: list[ProductoResponse]
    total: int
    page: int
    page_size: int


router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("", response_model=ProductoPaginatedResponse)
def listar_productos(
    q: str | None = None,
    bajo_stock: bool = False,
    precio_min: float | None = None,
    precio_max: float | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Producto)
    if q:
        query = query.filter(
            (Producto.nombre.ilike(f"%{q}%")) | (Producto.codigo.ilike(f"%{q}%"))
        )
    if bajo_stock:
        query = query.filter(Producto.stock < Producto.stock_minimo)
    if precio_min is not None:
        query = query.filter(Producto.precio >= precio_min)
    if precio_max is not None:
        query = query.filter(Producto.precio <= precio_max)

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("", response_model=ProductoResponse, status_code=201)
def crear_producto(payload: ProductoCreate, db: Session = Depends(get_db)):
    if db.query(Producto).filter(Producto.nombre == payload.nombre).first():
        raise HTTPException(status_code=409, detail="Nombre ya existe")
    producto = Producto(**payload.model_dump())
    db.add(producto)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Código ya existe")
    db.refresh(producto)
    return producto


@router.get("/{producto_id}", response_model=ProductoResponse)
def obtener_producto(producto_id: int, db: Session = Depends(get_db)):
    producto = db.get(Producto, producto_id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto


@router.put("/{producto_id}", response_model=ProductoResponse)
def editar_producto(producto_id: int, payload: ProductoUpdate, db: Session = Depends(get_db)):
    producto = db.get(Producto, producto_id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    if db.query(Producto).filter(Producto.nombre == payload.nombre, Producto.id != producto_id).first():
        raise HTTPException(status_code=409, detail="Nombre ya existe en otro producto")
    for field, value in payload.model_dump().items():
        setattr(producto, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Código ya existe en otro producto")
    db.refresh(producto)
    return producto


@router.delete("/{producto_id}", status_code=204)
def eliminar_producto(producto_id: int, db: Session = Depends(get_db)):
    producto = db.get(Producto, producto_id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    db.delete(producto)
    db.commit()
