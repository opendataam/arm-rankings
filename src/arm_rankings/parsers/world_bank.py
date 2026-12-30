"""Answers of the World Bank API collected by collectors.collect_world_bank."""

import json

from .common import LayoutError, Parsed, number, whole

FIELDS = {
    "wgi": {f"GOV_WGI_{code}.SC{suffix}": (f"wgi_{code.lower()}", name) for code in ("CC", "GE", "PV", "RL", "RQ", "VA")
            for suffix, name in (("", "score"), ("_LB", "score_lower"), ("_UB", "score_upper"))},
    "lpi": {"LP.LPI.OVRL.XQ": ("lpi", "score"), "LP.LPI.OVRL.XQ.LB": ("lpi", "score_lower"), "LP.LPI.OVRL.XQ.UB": ("lpi", "score_upper"),
            "LP.LPI.OVRL.RK": ("lpi", "rank_published"), "LP.LPI.OVRL.RK.LB": ("lpi", "rank_lower"), "LP.LPI.OVRL.RK.UB": ("lpi", "rank_upper")},
    "spi": {"IQ.SPI.OVRL": ("spi", "score")},
    "bready": {f"IC.BRE.{code}.OS": (f"bready_{code.lower()}", "score") for code in ("BE", "BI", "BL", "DR", "FS", "IT", "LB", "MC", "TX", "US")},
}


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
        return parsed

    return parse
