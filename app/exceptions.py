"""Excepciones de dominio: la UI las captura y muestra mensajes claros."""


class PymePulseError(Exception):
    """Error base de la aplicación."""


class ValidationError(PymePulseError):
    """Dato de entrada inválido."""


class NotFoundError(PymePulseError):
    """El registro solicitado no existe."""


class InsufficientStockError(PymePulseError):
    """No hay existencias suficientes para completar la operación."""
