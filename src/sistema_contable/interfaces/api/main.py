"""Punto de entrada de la API. Los routers de cada módulo se añaden fase a fase."""

from fastapi import FastAPI

from sistema_contable.config import settings

app = FastAPI(title="Sistema Contable", version="0.1.0")


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok", "entorno": settings.entorno}
