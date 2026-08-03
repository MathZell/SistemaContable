"""Punto de entrada de la API."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sistema_contable.config import settings
from sistema_contable.interfaces.api.routers import comprobantes, cuentas, importacion, mayor, reportes

app = FastAPI(title="Sistema Contable", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cuentas.router)
app.include_router(comprobantes.router)
app.include_router(mayor.router)
app.include_router(reportes.router)
app.include_router(importacion.router)


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok", "entorno": settings.entorno}
