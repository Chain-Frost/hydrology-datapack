from decimal import Decimal
from fractions import Fraction

import pytest

from tools.preparation.temporal_patterns import prepare_percentages


def d(*values: str) -> tuple[Decimal, ...]:
    return tuple(map(Decimal, values))


def test_relative_increments_and_dry_bin_are_preserved_at_the_cap() -> None:
    prepared = prepare_percentages(
        d("41.01", "0", "8.30", "5.00", "5.00", "5.00", "5.00", "5.00", "5.00", "20.64"),
        source_formats=("General",) * 10,
        expected_intervals=10,
    )
    assert prepared.original_total == Fraction(1999, 20)
    assert prepared.closure_bound == Fraction(1, 20)
    assert prepared.cumulative_fractions[1] == prepared.cumulative_fractions[2]
    assert prepared.cumulative_fractions[1] == Fraction(4101, 9995)
    assert prepared.cumulative_fractions[-1] == 1


def test_short_series_uses_tighter_rounding_allowance() -> None:
    with pytest.raises(ValueError, match="closure exceeds"):
        prepare_percentages(d("50", "50.02"), source_formats=("0.00",) * 2, expected_intervals=2)


def test_gap_above_global_cap_is_rejected() -> None:
    with pytest.raises(ValueError, match="closure exceeds"):
        prepare_percentages(
            d(*(["10"] * 11), "0"),
            source_formats=("0.00",) * 12,
            expected_intervals=12,
        )


@pytest.mark.parametrize(
    ("values", "expected", "message"),
    [
        (("50.001", "49.999"), 2, "no verified"),
        (("100",), 2, "Incomplete"),
        (("-1", "101"), 2, "nonnegative"),
        (("NaN", "100"), 2, "finite"),
    ],
)
def test_bad_sources_are_rejected(values: tuple[str, ...], expected: int, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        prepare_percentages(d(*values), source_formats=("General",) * len(values), expected_intervals=expected)


def test_avm_preserves_increment_shape_and_records_cumulative_difference() -> None:
    prepared = prepare_percentages(
        d("49.997", "0", "50.007"),
        source_formats=("0.00",) * 3,
        expected_intervals=3,
        reported_cumulative=d("50", "50", "100"),
        cumulative_formats=("0.00",) * 3,
    )
    assert prepared.original_total == Fraction(25001, 250)
    assert prepared.max_reported_difference == Fraction(1, 250)
    assert prepared.cumulative_fractions[1] == prepared.cumulative_fractions[2] == Fraction(49997, 100004)


@pytest.mark.parametrize(
    ("reported", "message"),
    [
        (("40", "40", "100"), "disagrees with source increments"),
        (("50", "50.01", "100"), "dry intervals"),
        (("50", "50"), "Incomplete"),
    ],
)
def test_inconsistent_avm_cumulative_is_rejected(reported: tuple[str, ...], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        prepare_percentages(
            d("50", "0", "50"),
            source_formats=("0.00",) * 3,
            expected_intervals=3,
            reported_cumulative=d(*reported),
            cumulative_formats=("0.00",) * len(reported),
        )
