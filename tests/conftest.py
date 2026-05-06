import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base
from models import Producto, Movimiento  # noqa: F401


@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def producto_base(db):
    p = Producto(nombre="Tornillo M6", codigo="TRN-M6", precio=0.15, stock=100, stock_minimo=20)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p
