"""The words the top card and the month picker use for a past, current or coming month."""

from dataclasses import replace
from datetime import date

import month_text as mt
from rto_logic import MonthSummary

NOVEMBER = MonthSummary(
    key="2026-11", first=date(2026, 11, 1), workdays=20, holidays=1, pto=0,
    required=12, attended=8, remaining=4, left=6, shortfall=0,
    is_past=False, is_current=True,
    share=40.0, sick=0, other=0, base=20, credit=0, total=12,
)


def month(when="current", **over) -> MonthSummary:
    return replace(NOVEMBER, is_past=when == "past", is_current=when == "current", **over)


# ---- the current month keeps the words it had before the card could change month


def test_current_month_with_days_to_go():
    assert mt.headline(month()) == (
        "4 more office days in November",
        "8 of 12 counted, 6 free workdays left to pick from.",
    )


def test_current_month_covered():
    assert mt.headline(month(attended=12, remaining=0)) == (
        "November is covered",
        "12 of 12 required days counted.",
    )


def test_current_month_that_cannot_be_met():
    assert mt.headline(month(left=1, shortfall=3)) == (
        "November needs 4 more days",
        "8 of 12 counted, and only 1 free workday left this month.",
    )


def test_current_month_with_nothing_required():
    assert mt.headline(month(required=0, total=0, attended=0, remaining=0, pto=3)) == (
        "No office days needed in November",
        "20 workdays this month, 3 of them off.",
    )


# ---- a month that is over


def test_past_month_covered():
    assert mt.headline(month("past", attended=12, remaining=0, left=0)) == (
        "November was covered",
        "12 of 12 required days counted.",
    )


def test_past_month_that_fell_short():
    assert mt.headline(month("past", attended=10, remaining=2, left=0, shortfall=2)) == (
        "November ended 2 days short",
        "10 of 12 required days counted.",
    )


def test_past_month_one_day_short_is_singular():
    head, _ = mt.headline(month("past", attended=11, remaining=1, left=0, shortfall=1))
    assert head == "November ended 1 day short"


def test_past_month_with_nothing_required():
    assert mt.headline(month("past", required=0, total=0, attended=0, remaining=0, left=0, pto=2, sick=1)) == (
        "No office days were needed in November",
        "20 workdays in November, 3 of them off.",
    )


# ---- a month still to come


def test_coming_month_with_nothing_marked():
    assert mt.headline(month("future", attended=0, remaining=12, left=20)) == (
        "12 office days needed in November",
        "0 of 12 counted, 20 free workdays to pick from.",
    )


def test_coming_month_partly_planned():
    assert mt.headline(month("future", attended=5, remaining=7, left=15)) == (
        "7 more office days in November",
        "5 of 12 counted, 15 free workdays to pick from.",
    )


def test_coming_month_already_covered():
    head, _ = mt.headline(month("future", attended=12, remaining=0, left=8))
    assert head == "November is covered"


def test_coming_month_that_cannot_be_met():
    assert mt.headline(month("future", attended=0, remaining=12, left=9, shortfall=3)) == (
        "November needs 12 more days",
        "0 of 12 counted, and only 9 free workdays in November.",
    )


def test_coming_month_with_nothing_required():
    assert mt.headline(month("future", required=0, total=0, attended=0, remaining=0)) == (
        "No office days needed in November",
        "20 workdays in November, 0 of them off.",
    )


# ---- the picker's one or two words under each month


def test_short_status():
    assert mt.short_status(month(required=0, total=0, remaining=0)) == "none due"
    assert mt.short_status(month(attended=12, remaining=0)) == "covered"
    assert mt.short_status(month("past", attended=12, remaining=0)) == "covered"
    assert mt.short_status(month("past", attended=10, remaining=2)) == "2 short"
    assert mt.short_status(month()) == "4 to go"
    assert mt.short_status(month("future", attended=0, remaining=12)) == "12 to go"


# ---- "count" agrees with the number in front of it


def test_logged_note_without_credited_days():
    assert mt.logged_note(month()) == "logged so far, and marked ahead"


def test_logged_note_with_one_credited_day_is_singular():
    assert mt.logged_note(month(credit=1)) == "logged so far, and marked ahead. 1 more day counts as in"


def test_logged_note_with_several_credited_days():
    assert mt.logged_note(month(credit=3)) == "logged so far, and marked ahead. 3 more days count as in"


def test_counted_note_agrees_with_the_days_counted():
    assert mt.counted_note(14, 21, 60) == "14 of 21 days count as in, the policy asks for 60%"
    assert mt.counted_note(1, 21, 60) == "1 of 21 days counts as in, the policy asks for 60%"
    assert mt.counted_note(0, 1, 62.5) == "0 of 1 day count as in, the policy asks for 62.5%"


# ---- the note under "Still to go"


def test_to_go_note_for_the_current_month_is_unchanged():
    assert mt.to_go_note(month(required=0, total=0, remaining=0), planned=0) == "nothing needed this month"
    assert mt.to_go_note(month(attended=12, remaining=0), planned=0) == "covered"
    assert mt.to_go_note(month(attended=12, remaining=0), planned=3) == "covered, with what you have planned"
    assert mt.to_go_note(month(), planned=0) == "6 free workdays left"


def test_to_go_note_for_other_months():
    assert mt.to_go_note(month("past", attended=10, remaining=2, left=0), planned=0) == "missed, the month is over"
    assert mt.to_go_note(month("past", attended=12, remaining=0, left=0), planned=0) == "covered"
    assert mt.to_go_note(month("future", required=0, total=0, remaining=0), planned=0) == "nothing needed in November"
    assert mt.to_go_note(month("future", attended=0, remaining=12, left=20), planned=0) == "20 free workdays left"
