"""SDG Index: the score of every year since 2000 recalculated with the present method, and the places since 2015."""

import re

from .common import LayoutError, Parsed, number, open_workbook, sheet_rows, whole

SCORES, SCORES_HEADER = "Backdated SDG Index", ("id", "country", "year", "indexreg_", "sdgi_s")
PLACES, PLACES_HEADER = "Backdated - Ranks over time", ("country Code ISO3", "country")


def places(workbook) -> dict:
    """Places by country and year. The number of columns grows by one with every edition."""
    if PLACES not in workbook.sheetnames:
        raise LayoutError(f"No sheet {PLACES!r}, there are {workbook.sheetnames}")
    sheet = workbook[PLACES]
    sheet.reset_dimensions()
    rows = sheet.iter_rows(values_only=True)
    header = [name for name in next(rows, ()) if name is not None]
    years = [re.fullmatch(r"(\d{4}) sdgi_r", str(name)) for name in header[2:]]
    if tuple(header[:2]) != PLACES_HEADER or not years or None in years:
        raise LayoutError(f"{PLACES}: the header has changed: {header}")
    return {(row[0], int(year[1])): whole(value, f"{PLACES}, {row[0]}, {year[1]}")
            for row in rows if row[0] for year, value in zip(years, row[2:])}


def parse(raw: bytes) -> Parsed:
    parsed, workbook = Parsed(), open_workbook(raw)
    ranks = places(workbook)
    for index, row in sheet_rows(workbook, SCORES, 1, SCORES_HEADER):
        where = f"{SCORES}!E{index}"
        year = whole(row["year"], where)
        parsed.add("sdg", row["id"], row["country"], year, where, score=number(row["sdgi_s"], where), rank_published=ranks.pop((row["id"], year), None))
    lost = [key for key, rank in ranks.items() if rank is not None]
    if lost:
        raise LayoutError(f"{PLACES}: places without a score: {lost[:5]}")
    return parsed
