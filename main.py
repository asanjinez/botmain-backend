from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Inventario API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers import productos as productos_router
app.include_router(productos_router.router)

from routers import inventario as inventario_router
app.include_router(inventario_router.router)

from routers import movimientos as movimientos_router
app.include_router(movimientos_router.router)

from routers import sse as sse_router
app.include_router(sse_router.router)
