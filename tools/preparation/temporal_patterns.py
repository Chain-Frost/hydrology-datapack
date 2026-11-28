"""Bounded preparation of complete GTSMR percentage series from verified cells."""

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate
from math import isfinite
from typing import Literal

MAX_CLOSURE_PCT_POINTS = Fraction(1, 20)
_CENT = Fraction(1, 100)
_HALF_CENT = _CENT / 2
_PERCENT_TOTAL = 100

SourceFormat = Literal["0.00", "General"]


@dataclass(frozen=True, slots=True)
class PreparedPercentages:
    """Exact ratios and reconciliation evidence before JSON float encoding."""

    original_total: Fraction
    closure_bound: Fraction
    cumulative_fractions: tuple[Fraction, ...]
    max_reported_difference: Fraction | None


def _source_percentages(values: Sequence[Decimal], source_formats: Sequence[SourceFormat]) -> tuple[Fraction, ...]:
    if len(values) != len(source_formats) or not values:
        raise ValueError("Expected one verified source format per complete series cell")
    fractions: list[Fraction] = []
    for value, number_format in zip(values, source_formats, strict=True):
        if not value.is_finite() or value < 0:
            raise ValueError("Source percentages must be finite and nonnegative")
        fraction = Fraction(value)
        if number_format == "General" and fraction % _CENT:
            raise ValueError("General-format source has no verified hundredth-percent precision")
        if number_format not in ("0.00", "General"):
            raise ValueError("Source precision is unverified")
        fractions.append(fraction)
    return tuple(fractions)


def prepare_percentages(
    increments: Sequence[Decimal],
    *,
    source_formats: Sequence[SourceFormat],
    expected_intervals: int,
    reported_cumulative: Sequence[Decimal] | None = None,
    cumulative_formats: Sequence[SourceFormat] = (),
) -> PreparedPercentages:
    """Preserve all relative increments using one observed total as the divisor.

    Each verified hundredth-percent increment contributes a half-cent rounding
    allowance, capped by the candidate policy at 0.05 percentage points overall.
    If present, the AVM cumulative column must agree within the accumulated
    rounding allowance plus its own display precision, and agree on dry bins.
    """
    if expected_intervals < 1 or len(increments) != expected_intervals:
        raise ValueError("Incomplete source interval sequence")
    raw = _source_percentages(increments, source_formats)
    running = tuple(accumulate(raw, initial=Fraction(0)))
    total = running[-1]
    bound = min(MAX_CLOSURE_PCT_POINTS, expected_intervals * _HALF_CENT)
    if total <= 0 or abs(total - _PERCENT_TOTAL) > bound:
        raise ValueError("Source closure exceeds the bounded rounding allowance")
    difference = None
    if reported_cumulative is not None:
        if len(reported_cumulative) != expected_intervals:
            raise ValueError("Incomplete AVM cumulative sequence")
        reported = _source_percentages(reported_cumulative, cumulative_formats)
        previous = Fraction(0)
        maximum = Fraction(0)
        for i, (actual, stated) in enumerate(zip(running[1:], reported, strict=True), 1):
            if stated < previous or (stated == previous) != (raw[i - 1] == 0):
                raise ValueError("AVM cumulative column disagrees with source order or dry intervals")
            residual = abs(actual - stated)
            if residual > (i + 1) * _HALF_CENT:
                raise ValueError("AVM cumulative column disagrees with source increments")
            maximum = max(maximum, residual)
            previous = stated
        difference = maximum
    elif cumulative_formats:
        raise ValueError("Unexpected AVM cumulative formats without source values")
    normalized = tuple(value / total for value in running)
    # V1 stores binary64 cumulative depths. Refuse lost wet intervals at that boundary.
    encoded = tuple(map(float, normalized))
    if any(
        not isfinite(current) or (current == prior) != (increment == 0)
        for prior, current, increment in zip(encoded[:-1], encoded[1:], raw, strict=True)
    ):
        raise ValueError("Prepared fractions cannot preserve source wet and dry intervals")
    return PreparedPercentages(total, bound, normalized, difference)
