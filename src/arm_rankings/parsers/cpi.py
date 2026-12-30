"""Corruption Perceptions Index: the sheet with the results of every year since 2012."""

from .common import Parsed, number, open_workbook, sheet_rows, whole

SHEET = "CPI Historical"
HEADER = ("Country / Territory", "ISO3", "Year", "Region", "CPI score", "Rank", "Standard error", "Number of sources", "Lower CI", "Upper CI")


def parse(raw: bytes) -> Parsed:
    parsed = Parsed()
    for index, row in sheet_rows(open_workbook(raw), SHEET, 4, HEADER):
        where = f"{SHEET}!E{index}"
        parsed.add("cpi", row["ISO3"], row["Country / Territory"], whole(row["Year"], where), where,
                   score=number(row["CPI score"], where), rank_published=whole(row["Rank"], where),
                   score_lower=number(row["Lower CI"], where), score_upper=number(row["Upper CI"], where))
    return parsed
