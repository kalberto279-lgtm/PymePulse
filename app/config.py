"""Configuración central de PymePulse (rutas y constantes)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.getenv("PYMEPULSE_DB", BASE_DIR / "data" / "pymepulse.db"))
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"
BUSINESS_NAME = os.getenv("PYMEPULSE_BUSINESS", "Minisúper Demo")
CURRENCY = "$"
APP_NAME = "PymePulse"
TAGLINE = "El pulso de tu negocio, en tiempo real"
