"""Validación de entradas. Toda entrada de usuario pasa por aquí."""
import math
import re

from app.exceptions import ValidationError


def require_text(value, field: str, max_len: int = 100) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"«{field}» es obligatorio.")
    text = value.strip()
    if len(text) > max_len:
        raise ValidationError(f"«{field}» no puede superar {max_len} caracteres.")
    return text


def require_number(value, field: str, minimum: float = 0.0, exclusive: bool = False) -> float:
    try:
        if isinstance(value, bool):
            raise TypeError
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"«{field}» debe ser un número.") from None
    if math.isnan(number) or math.isinf(number):
        raise ValidationError(f"«{field}» no es un número válido.")
    if number < minimum or (exclusive and number == minimum):
        op = "mayor que" if exclusive else "al menos"
        raise ValidationError(f"«{field}» debe ser {op} {minimum:g}.")
    return round(number, 2)


EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")
PHONE_RE = re.compile(r"^\+?[\d\s-]{8,15}$")


def optional_email(value) -> str | None:
    text = (value or "").strip().lower()
    if not text:
        return None
    if not EMAIL_RE.match(text):
        raise ValidationError(f"«{text}» no es un correo válido.")
    return text


def optional_phone(value) -> str | None:
    text = (value or "").strip()
    if not text:
        return None
    if not PHONE_RE.match(text):
        raise ValidationError("El teléfono debe tener entre 8 y 15 dígitos (ej. 7777-8888).")
    return text


def require_int(value, field: str, minimum: int = 0) -> int:
    number = require_number(value, field, minimum=minimum)
    if number != int(number):
        raise ValidationError(f"«{field}» debe ser un número entero.")
    return int(number)
