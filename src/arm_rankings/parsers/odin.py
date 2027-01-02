"""Open Data Inventory, collected by collectors.collect_odin: the overall score and the place of every country in every edition."""

import json

from .common import Parsed, number, whole


def parse(raw: bytes) -> Parsed:
    parsed = Parsed()
    for code, name, year, score, rank in json.loads(raw)["rows"]:
        where = f"{code}, {year}"
        parsed.add("odin", code, name, year, where, score=number(score, where), rank_published=whole(rank, where))
    return parsed
