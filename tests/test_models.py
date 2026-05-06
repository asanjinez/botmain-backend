from sqlalchemy import inspect
from database import engine
from models import Producto, Movimiento  # noqa: F401
import database

def test_tablas_creadas():
    database.Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    tablas = inspector.get_table_names()
    assert "productos" in tablas
    assert "movimientos" in tablas
