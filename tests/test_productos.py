import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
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


PAYLOAD = {
    "nombre": "Tornillo M6",
    "codigo": "TRN-M6",
    "descripcion": "Test",
    "precio": 0.15,
    "stock": 100,
    "stock_minimo": 20,
}


def test_crear_producto(client):
    r = client.post("/productos", json=PAYLOAD)
    assert r.status_code == 201
    data = r.json()
    assert data["codigo"] == "TRN-M6"
    assert data["id"] is not None


def test_crear_producto_codigo_duplicado(client):
    client.post("/productos", json=PAYLOAD)
    r = client.post("/productos", json=PAYLOAD)
    assert r.status_code == 409


def test_listar_productos(client):
    client.post("/productos", json=PAYLOAD)
    r = client.get("/productos")
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 1
    assert len(body["items"]) == 1


def test_filtro_bajo_stock(client):
    client.post("/productos", json={**PAYLOAD, "stock": 5, "stock_minimo": 20})
    client.post("/productos", json={**PAYLOAD, "codigo": "OTR-01", "stock": 100, "stock_minimo": 20})
    r = client.get("/productos?bajo_stock=true")
    assert r.json()["total"] == 1


def test_filtro_precio(client):
    client.post("/productos", json={**PAYLOAD, "precio": 1.00})
    client.post("/productos", json={**PAYLOAD, "codigo": "OTR-01", "precio": 5.00})
    r = client.get("/productos?precio_max=2.0")
    assert r.json()["total"] == 1


def test_obtener_producto(client):
    created = client.post("/productos", json=PAYLOAD).json()
    r = client.get(f"/productos/{created['id']}")
    assert r.status_code == 200


def test_obtener_producto_inexistente(client):
    r = client.get("/productos/9999")
    assert r.status_code == 404


def test_editar_producto(client):
    created = client.post("/productos", json=PAYLOAD).json()
    r = client.put(f"/productos/{created['id']}", json={**PAYLOAD, "nombre": "Tornillo M8"})
    assert r.status_code == 200
    assert r.json()["nombre"] == "Tornillo M8"


def test_eliminar_producto(client):
    created = client.post("/productos", json=PAYLOAD).json()
    r = client.delete(f"/productos/{created['id']}")
    assert r.status_code == 204
    assert client.get(f"/productos/{created['id']}").status_code == 404


def test_busqueda_por_nombre(client):
    client.post("/productos", json=PAYLOAD)
    r = client.get("/productos?q=tornillo")
    assert r.json()["total"] == 1
    r2 = client.get("/productos?q=xyz")
    assert r2.json()["total"] == 0
