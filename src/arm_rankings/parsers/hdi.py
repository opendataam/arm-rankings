"""Human Development Index: one row for each country, one column for each year. The other 1000 columns of the file are not loaded."""

import re

from .common import LayoutError, Parsed, number, read_csv, whole


def parse(raw: bytes) -> Parsed:
    parsed = Parsed()
    rows = read_csv(raw, ("iso3", "country"), encoding="cp1252")
    years = [int(name[4:]) for name in rows[0][1] if re.fullmatch(r"hdi_\d{4}", name)]
    ranks = [int(name[9:]) for name in rows[0][1] if re.fullmatch(r"hdi_rank_\d{4}", name)]
    if not years or ranks != [max(years)]:
        raise LayoutError(f"Values of {years} and places of {ranks}")
    for line, row in rows:
        for year in years:
            where = f"line {line}, hdi_{year}"
            score = number(row[f"hdi_{year}"], where)
            if score is not None:
                rank = whole(row[f"hdi_rank_{year}"], where) if year in ranks else None
                parsed.add("hdi", row["iso3"], row["country"], year, where, score=score, rank_published=rank)
    return parsed
