"""Composite indices of UNDP: one row for each country, one column for each year. Three of the series are loaded: the Human Development
Index, the Gender Inequality Index and life expectancy. The other 1000 columns of the file are not."""

import re

from .common import LayoutError, Parsed, number, read_csv, whole

SERIES = {"hdi": "hdi", "gii": "gender", "le": "life"}  # prefix of the columns -> our indicator
RANKED = {"hdi", "gii"}  # with the place of the last year


def parse(raw: bytes) -> Parsed:
    parsed = Parsed()
    rows = read_csv(raw, ("iso3", "country"), encoding="cp1252")
    for prefix, indicator in SERIES.items():
        years = [int(name.rsplit("_", 1)[1]) for name in rows[0][1] if re.fullmatch(rf"{prefix}_\d{{4}}", name)]
        ranks = [int(name.rsplit("_", 1)[1]) for name in rows[0][1] if re.fullmatch(rf"{prefix}_rank_\d{{4}}", name)]
        if not years or ranks != ([max(years)] if prefix in RANKED else []):
            raise LayoutError(f"{prefix}: values of {years} and places of {ranks}")
        for line, row in rows:
            for year in years:
                where = f"line {line}, {prefix}_{year}"
                score = number(row[f"{prefix}_{year}"], where)
                if score is not None:
                    rank = whole(row[f"{prefix}_rank_{year}"], where) if year in ranks else None
                    parsed.add(indicator, row["iso3"], row["country"], year, where, score=score, rank_published=rank)
    return parsed
