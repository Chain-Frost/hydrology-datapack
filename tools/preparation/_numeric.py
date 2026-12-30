"""Numerical validation shared by schema-checked rainfall tables."""

import math

from tools.contract import PackError


def require_finite(value: float, table: str) -> None:
    """Reject nonfinite values and integers outside binary64 range without rounding source data."""
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite:
        raise PackError(f"{table} values must be finite binary64 numbers")
