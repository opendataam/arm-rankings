"""Liberal democracy index of V-Dem in the table of Our World in Data."""

from .common import Parsed, number, read_csv, whole

FIRST_YEAR = 1991  # earlier years have states that no longer exist and Armenia as a part of the USSR
SCORE = "libdem_vdem__estimate_best"


def parse(raw: bytes) -> Parsed:
    parsed = Parsed()
    for line, row in read_csv(raw, ("entity", "code", "year", SCORE)):
        where = f"line {line}"
        year = whole(row["year"], where)
        if year < FIRST_YEAR:
            parsed.n_source += 1
            parsed.skipped[f"years before {FIRST_YEAR}"] += 1
            continue
        parsed.add("vdem_libdem", row["code"], row["entity"], year, where, score=number(row[SCORE], where))
    return parsed
