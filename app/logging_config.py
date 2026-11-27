"""Configuración de logging a consola y archivo."""
import logging

from app import config


def setup_logging(level: int = logging.INFO) -> None:
    root = logging.getLogger()
    if root.handlers:  # evita duplicados en los reruns de Streamlit
        return
    config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    fmt = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
    logging.basicConfig(
        level=level,
        format=fmt,
        handlers=[logging.StreamHandler(), logging.FileHandler(config.LOGS_DIR / "app.log", encoding="utf-8")],
    )
