"""Answers of the World Bank API collected by collectors.collect_world_bank."""

import json
from collections import Counter

from .common import LayoutError, Parsed, number, whole

FIELDS = {
    "wgi": {f"GOV_WGI_{code}.SC{suffix}": (f"wgi_{code.lower()}", name) for code in ("CC", "GE", "PV", "RL", "RQ", "VA")
            for suffix, name in (("", "score"), ("_LB", "score_lower"), ("_UB", "score_upper"))},
    "lpi": {"LP.LPI.OVRL.XQ": ("lpi", "score"), "LP.LPI.OVRL.XQ.LB": ("lpi", "score_lower"), "LP.LPI.OVRL.XQ.UB": ("lpi", "score_upper"),
            "LP.LPI.OVRL.RK": ("lpi", "rank_published"), "LP.LPI.OVRL.RK.LB": ("lpi", "rank_lower"), "LP.LPI.OVRL.RK.UB": ("lpi", "rank_upper")},
    "spi": {"IQ.SPI.OVRL": ("spi", "score")},
    "gdp": {"NY.GDP.PCAP.CD": ("gdp_nominal", "score"), "NY.GDP.PCAP.PP.CD": ("gdp_ppp", "score"), "NY.GDP.MKTP.KD.ZG": ("growth", "score"),
            "SH.XPD.OOPC.CH.ZS": ("oop", "score"), "EN.ATM.PM25.MC.M3": ("pm25", "score")},
    "bready": {f"IC.BRE.{code}.OS": (f"bready_{code.lower()}", "score") for code in ("BE", "BI", "BL", "DR", "FS", "IT", "LB", "MC", "TX", "US")},
}


def without_unfinished_years(parsed: Parsed) -> Parsed:
    """A last year with less than half of the lines of the year before it is still being filled in: no place can be counted from it."""
    lines = Counter((value["indicator_code"], value["data_year"]) for value in parsed.values)
    years = {}
    for indicator, year in sorted(lines):
        years.setdefault(indicator, []).append(year)
    unfinished = {(indicator, known[-1]) for indicator, known in years.items()
                  if len(known) > 1 and lines[indicator, known[-1]] * 2 < lines[indicator, known[-2]]}
    kept = [value for value in parsed.values if (value["indicator_code"], value["data_year"]) not in unfinished]
    if unfinished:
        parsed.skipped["last year, which most countries have not reported yet"] += len(parsed.values) - len(kept)
    parsed.values = kept
    return parsed


def parser(ranking: str):
    fields = FIELDS[ranking]

    def parse(raw: bytes) -> Parsed:
        parsed, answer = Parsed(), json.loads(raw)
        if set(answer["indicators"]) != set(fields):
            raise LayoutError(f"Indicators of the answer differ from the expected ones: {sorted(set(answer['indicators']) ^ set(fields))}")
        for code, name, year, values in answer["rows"]:
            where = f"{name}, {year}"
            records = {}
            for source, value in values.items():
                indicator, column = fields[source]
                records.setdefault(indicator, {})[column] = (whole if column.startswith("rank") else number)(value, f"{where}, {source}")
            for indicator, record in records.items():
                if "score" not in record:
                    raise LayoutError(f"{where}: {indicator} has {sorted(record)} without a score")
                parsed.add(indicator, code, name, int(year), where, **record)
        return without_unfinished_years(parsed)

    return parse
