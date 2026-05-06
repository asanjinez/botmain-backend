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
        "precio": 0.15, "stock": 100, "stock_minimo": 20
    })
    return r.json()["id"]


def test_entrada_aumenta_stock(client, producto_id):
    with patch("services.inventory_service.sse_manager.broadcast", new_callable=AsyncMock):
        r = client.post("/inventario", json={"producto_id": producto_id, "tipo": "entrada", "cantidad": 50})
    assert r.status_code == 201
    body = r.json()
    assert body["producto"]["stock"] == 150
    assert body["movimiento"]["tipo"] == "entrada"


def test_salida_reduce_stock(client, producto_id):
    with patch("services.inventory_service.sse_manager.broadcast", new_callable=AsyncMock):
        r = client.post("/inventario", json={"producto_id": producto_id, "tipo": "salida", "cantidad": 30})
    assert r.status_code == 201
    assert r.json()["producto"]["stock"] == 70


def test_salida_stock_insuficiente(client, producto_id):
    with patch("services.inventory_service.sse_manager.broadcast", new_callable=AsyncMock):
        r = client.post("/inventario", json={"producto_id": producto_id, "tipo": "salida", "cantidad": 999})
    assert r.status_code == 422


def test_producto_inexistente(client):
    with patch("services.inventory_service.sse_manager.broadcast", new_callable=AsyncMock):
        r = client.post("/inventario", json={"producto_id": 9999, "tipo": "entrada", "cantidad": 10})
    assert r.status_code == 404
