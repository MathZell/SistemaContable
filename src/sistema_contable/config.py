"""Configuración de la aplicación, cargada desde variables de entorno / .env."""

from __future__ import annotations

from decimal import ROUND_HALF_UP
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Política de redondeo única para todo el sistema (importes en Soles/Dólares).
DECIMALES_IMPORTE = 2
REDONDEO_IMPORTE = ROUND_HALF_UP

# Tolerancia por defecto para comparar cifras del sistema contra el Excel origen.
TOLERANCIA_CUADRE = "0.01"

# IGV general vigente.
IGV_TASA = "0.18"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_prefix="SC_", extra="ignore")

    database_url: str = f"sqlite:///{BASE_DIR / 'sistema_contable.db'}"
    excel_path: Path = BASE_DIR / "data" / "00__Mayo_2026_-_Import_Estado_Financiero.xlsx"
    entorno: str = "desarrollo"


settings = Settings()
