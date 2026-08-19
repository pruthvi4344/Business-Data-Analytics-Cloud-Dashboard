from datetime import date

from app.services.kpi_service import DEFAULT_WINDOW_DAYS, _prior_range, resolve_range


def test_resolve_range_defaults_to_trailing_window_when_unset():
    date_from, date_to = resolve_range(None, None)
    assert date_to == date.today()
    assert (date_to - date_from).days == DEFAULT_WINDOW_DAYS - 1


def test_resolve_range_fills_missing_from_using_default_window():
    date_from, date_to = resolve_range(None, date(2026, 6, 30))
    assert date_to == date(2026, 6, 30)
    assert (date_to - date_from).days == DEFAULT_WINDOW_DAYS - 1


def test_resolve_range_passes_through_explicit_bounds():
    date_from, date_to = resolve_range(date(2026, 1, 1), date(2026, 1, 31))
    assert date_from == date(2026, 1, 1)
    assert date_to == date(2026, 1, 31)


def test_prior_range_is_equal_length_and_immediately_before():
    date_from, date_to = date(2026, 2, 1), date(2026, 2, 28)  # 28-day window
    prior_from, prior_to = _prior_range(date_from, date_to)
    assert prior_to == date(2026, 1, 31)
    assert (prior_to - prior_from).days == (date_to - date_from).days
    assert (date_to - date_from).days == (prior_to - prior_from).days


def test_prior_range_single_day_window():
    date_from = date_to = date(2026, 3, 15)
    prior_from, prior_to = _prior_range(date_from, date_to)
    assert prior_from == prior_to == date(2026, 3, 14)
