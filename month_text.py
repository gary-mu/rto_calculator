"""The words for one month: the top card's headline and second line, the
one or two words under each month in the picker, and the note under "Still
to go". Each reads a MonthSummary, which knows whether the month is over,
running or still to come."""

from __future__ import annotations

from rto_logic import MonthSummary


def plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def headline(m: MonthSummary) -> tuple[str, str]:
    """The headline and the line under it, for a past, current or coming month."""
    name = f"{m.first:%B}"
    counted = m.attended + m.credit
    off = m.pto + m.sick + m.other
    if m.required == 0:
        head = f"No office days were needed in {name}" if m.is_past else f"No office days needed in {name}"
        when = "this month" if m.is_current else f"in {name}"
        return head, f"{plural(m.workdays, 'workday')} {when}, {off} of them off."
    if m.remaining == 0:
        return f"{name} {'was' if m.is_past else 'is'} covered", f"{counted} of {m.total} required days counted."
    if m.is_past:
        return f"{name} ended {plural(m.remaining, 'day')} short", f"{counted} of {m.total} required days counted."
    if m.shortfall:
        where = "left this month" if m.is_current else f"in {name}"
        return (
            f"{name} needs {plural(m.remaining, 'more day')}",
            f"{counted} of {m.total} counted, and only {plural(m.left, 'free workday')} {where}.",
        )
    if m.is_current or counted:
        head = f"{plural(m.remaining, 'more office day')} in {name}"
    else:
        head = f"{plural(m.remaining, 'office day')} needed in {name}"
    tail = "left to pick from" if m.is_current else "to pick from"
    return head, f"{counted} of {m.total} counted, {plural(m.left, 'free workday')} {tail}."


def short_status(m: MonthSummary) -> str:
    """Where a month stands, short enough to sit under its name in the picker."""
    if m.required == 0:
        return "none due"
    if m.remaining == 0:
        return "covered"
    if m.is_past:
        return f"{m.remaining} short"
    return f"{m.remaining} to go"


def counted_note(done: int, base: int, target: float) -> str:
    """The line under a progress bar: the days that count toward the policy's percentage."""
    verb = "counts" if done == 1 else "count"
    return f"{done} of {plural(base, 'day')} {verb} as in, the policy asks for {target:g}%"


def logged_note(m: MonthSummary) -> str:
    """The note under the "Been / planned in" figure."""
    note = "logged so far, and marked ahead"
    if m.credit:
        note += f". {plural(m.credit, 'more day')} {'counts' if m.credit == 1 else 'count'} as in"
    return note


def to_go_note(m: MonthSummary, planned: int) -> str:
    """The note under the "Still to go" figure."""
    if m.required == 0:
        return "nothing needed this month" if m.is_current else f"nothing needed in {m.first:%B}"
    if m.remaining == 0:
        return "covered, with what you have planned" if planned else "covered"
    if m.is_past:
        return "missed, the month is over"
    return f"{plural(m.left, 'free workday')} left"
