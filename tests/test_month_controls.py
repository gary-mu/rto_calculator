"""The top card and the calendar each have month arrows. Both step one shared
month, so the card, the four figures and the calendar always name the same
one. These tests run the whole page and press the real buttons."""

import json
import re
from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "rto_app.py")


def open_page() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.button(key="skip_saved_btn").click().run()  # a test has no saved days to wait for
    assert not at.exception
    return at


def press(at: AppTest, key: str) -> None:
    at.button(key=key).click().run()
    assert not at.exception


def pick(at: AppTest, month: int) -> date:
    """Choose a month of this year from the top card's menu."""
    today = at.session_state["today"]
    first = date(today.year, month, 1)
    press(at, "pickmonth_now" if first == today.replace(day=1) else f"pickmonth_{first:%Y-%m}")
    return first


def markup(at: AppTest, marker: str) -> str:
    return next(h.proto.body for h in at.get("html") if marker in h.proto.body)


def calendar_months(at: AppTest) -> set[str]:
    """The months of the days the calendar draws, as "2026-11"."""
    for el in at.get("component_instance"):
        args = json.loads(el.proto.json_args)
        if "cells" in args:
            return {cell["d"][:7] for cell in args["cells"] if cell}
    raise AssertionError("the calendar was not drawn")


def assert_in_step(at: AppTest, first: date) -> None:
    """Every part of the page that names a month names this one."""
    name, label = f"{first:%B}", f"{first:%B} {first.year}"
    assert at.get("popover")[0].proto.popover.label == label  # the month's name on the top card
    assert name in re.findall(r"<h1>(.*?)</h1>", markup(at, "<h1>"))[0]  # the card's headline
    assert f"Required in {name}<" in markup(at, 'class="stats"')  # the four figures
    assert f"<h2>{label}</h2>" in markup(at, 'class="month-note"')  # the title above the calendar
    assert calendar_months(at) == {f"{first:%Y-%m}"}  # the days in the calendar


def months_on(first: date, step: int) -> date:
    return date(first.year, first.month + step, 1)


def test_the_page_opens_with_every_part_on_this_month():
    at = open_page()
    assert_in_step(at, at.session_state["today"].replace(day=1))


def test_the_cards_arrows_move_the_calendar():
    at = open_page()
    june = pick(at, 6)
    press(at, "band_next")
    assert_in_step(at, months_on(june, 1))
    press(at, "band_prev")
    press(at, "band_prev")
    assert_in_step(at, months_on(june, -1))


def test_the_calendars_arrows_move_the_card():
    at = open_page()
    june = pick(at, 6)
    press(at, "next_month")
    assert_in_step(at, months_on(june, 1))
    press(at, "prev_month")
    press(at, "prev_month")
    assert_in_step(at, months_on(june, -1))


def test_the_two_sets_of_arrows_can_be_mixed():
    at = open_page()
    here = pick(at, 6)
    for key, step in [("band_next", 1), ("next_month", 1), ("band_prev", -1), ("prev_month", -1), ("prev_month", -1), ("band_next", 1)]:
        press(at, key)
        here = months_on(here, step)
        assert_in_step(at, here)


def test_the_menu_and_this_month_move_everything():
    at = open_page()
    today = at.session_state["today"]
    away = pick(at, 3 if today.month != 3 else 4)
    assert_in_step(at, away)
    press(at, "band_now")
    assert_in_step(at, today.replace(day=1))


def test_both_sets_of_arrows_stop_at_the_same_ends():
    at = open_page()
    pick(at, 1)
    assert at.button(key="band_prev").disabled and at.button(key="prev_month").disabled
    assert not at.button(key="band_next").disabled and not at.button(key="next_month").disabled
    pick(at, 12)
    assert at.button(key="band_next").disabled and at.button(key="next_month").disabled
    assert not at.button(key="band_prev").disabled and not at.button(key="prev_month").disabled
