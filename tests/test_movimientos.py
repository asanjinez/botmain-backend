import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from unittest.mock import AsyncMock, patch
from main import app
from database import Base, get_db


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def producto_id(client):
    r = client.post("/productos", json={
        "nombre": "Tornillo M6", "codigo": "TRN-M6",
        "precio": 0.15, "stock": 200, "stock_minimo": 20
    })
    return r.json()["id"]


def _mov(client, producto_id, tipo, cantidad):
    with patch("services.inventory_service.sse_manager.broadcast", new_callable=AsyncMock):
        client.post("/inventario", json={"producto_id": producto_id, "tipo": tipo, "cantidad": cantidad})


def test_listar_movimientos(client, producto_id):
    _mov(client, producto_id, "entrada", 50)
    _mov(client, producto_id, "salida", 10)
    r = client.get("/movimientos")
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 2


def test_filtro_por_tipo(client, producto_id):
    _mov(client, producto_id, "entrada", 50)
    _mov(client, producto_id, "salida", 10)
    r = client.get("/movimientos?tipo=entrada")
    assert r.json()["total"] == 1


def test_filtro_por_producto(client, producto_id):
    _mov(client, producto_id, "entrada", 50)
    r = client.get(f"/movimientos?producto_id={producto_id}")
    assert r.json()["total"] == 1


def test_respuesta_incluye_nombre_producto(client, producto_id):
    _mov(client, producto_id, "entrada", 50)
    r = client.get("/movimientos")
    assert r.json()["items"][0]["producto_nombre"] == "Tornillo M6"
