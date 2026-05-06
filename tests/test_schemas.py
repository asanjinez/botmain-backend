import pytest
from pydantic import ValidationError
from schemas import ProductoCreate, MovimientoCreate


def test_producto_precio_negativo_falla():
    with pytest.raises(ValidationError):
        ProductoCreate(nombre="X", codigo="X", precio=-1, stock=0, stock_minimo=0)


def test_movimiento_cantidad_cero_falla():
    with pytest.raises(ValidationError):
        MovimientoCreate(producto_id=1, tipo="entrada", cantidad=0)


def test_movimiento_cantidad_negativa_falla():
    with pytest.raises(ValidationError):
        MovimientoCreate(producto_id=1, tipo="entrada", cantidad=-5)


def test_movimiento_tipo_invalido_falla():
    with pytest.raises(ValidationError):
        MovimientoCreate(producto_id=1, tipo="ajuste", cantidad=10)


def test_movimiento_valido():
    m = MovimientoCreate(producto_id=1, tipo="salida", cantidad=5)
    assert m.cantidad == 5
