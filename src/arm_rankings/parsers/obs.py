"""Open Budget Index: Data360 (see data360.py) and, for the edition it does not have yet, the table of Factbase (collectors.collect_factbase)."""

import json

from . import data360
from .common import Parsed, number

FIRST_YEAR = 2025  # the years before are in Data360, with the places of the publisher


def parse(raw: bytes) -> Parsed:
    content = json.loads(raw)
    if "metric" not in content:
        return data360.parser("obs")(raw)
    parsed = Parsed()
    for code, name, year, score in content["rows"]:
        where = f"{code}, {year}"
        if year < FIRST_YEAR:
            parsed.n_source += 1
            parsed.skipped["years taken from Data360"] += 1
            continue
        parsed.add("obs", code, name, year, where, score=number(score, where))
    return parsed
