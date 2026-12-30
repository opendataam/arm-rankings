"""The hand-written tables of data/reference."""

import csv

from . import config


def reference(name: str) -> list[dict]:
    """A table of data/reference. Empty fields are NULL."""
    with (config.REFERENCE_DIR / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        return [{key: value or None for key, value in row.items()} for row in csv.DictReader(stream)]


def released_as(kind: str) -> tuple:
    """Rankings by what their licence lets this project publish: `open` (the released database), `separate` (a file of their own,
    the licence asks for the same licence of everything that contains the data) or `local` (nothing: they are only in a
    database built on this computer, and their files stay out of git)."""
    return tuple(row["ranking_code"] for row in reference("rankings") if row["release"] == kind)
