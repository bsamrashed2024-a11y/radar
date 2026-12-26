"""Exact decimal parsing and canonical serialization for financial values."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation


class DecimalValueError(ValueError):
    pass


def decimal_value(value: str | int | Decimal, *, positive: bool = False,
                  non_negative: bool = False) -> Decimal:
    if isinstance(value, bool) or isinstance(value, float):
        raise DecimalValueError("binary_float_not_accepted")
    try:
        result = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise DecimalValueError("invalid_decimal") from exc
    if not result.is_finite():
        raise DecimalValueError("non_finite_decimal")
    if positive and result <= 0:
        raise DecimalValueError("decimal_must_be_positive")
    if non_negative and result < 0:
        raise DecimalValueError("decimal_must_be_non_negative")
    return result


def canonical_decimal(value: str | int | Decimal, *, positive: bool = False,
                      non_negative: bool = False) -> str:
    number = decimal_value(value, positive=positive, non_negative=non_negative)
    normalized = number.normalize()
    # Avoid exponent notation in the persisted canonical representation.
    return format(normalized, "f") if normalized else "0"
