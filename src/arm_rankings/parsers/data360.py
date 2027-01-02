"""Answers of the World Bank Data360 API collected by collectors.collect_data360: indexes of other publishers, countries by ISO code."""

import json

from .common import LayoutError, Parsed, number, whole

# value of the source (indicator and unit) -> our indicator and column
FIELDS = {
    "egdi": {"UN_EGDI_EGDI 0_TO_1": ("egdi", "score")},
    "obs": {"IBP_OBS_OBI 0_TO_100": ("obs", "score"), "IBP_OBS_RANK RANK": ("obs", "rank_published")},
    "fiw": {"FH_FIW_TOTAL 0_TO_100": ("fiw", "score"), "FH_FIW_STATUS CAT": ("fiw", "category")},
    "inform": {"INFORM_OVRL 0_TO_10": ("inform", "score")},
    "ttdi": {"WEF_TTDI_TTDI SCORE": ("ttdi", "score"), "WEF_TTDI_TTDI RANK": ("ttdi", "rank_published")},
}
REPEATED = {"WEF_TTDI_TTDI IX"}  # the score once more under another name of the unit
CATEGORIES = {"F", "PF", "NF"}
# The source dates Freedom in the World by its edition, which describes the year before.
YEARS_BACK = {"fiw": 1}


def parser(ranking: str):
    fields = FIELDS[ranking]

    def parse(raw: bytes) -> Parsed:
        parsed = Parsed()
        for code, period, values in json.loads(raw)["rows"]:
            where, records = f"{code}, {period}", {}
            for source, value in values.items():
                if source in REPEATED:
                    continue
                if source not in fields:
                    raise LayoutError(f"{where}: unknown value {source!r}")
                indicator, column = fields[source]
                if column == "category" and value not in CATEGORIES:
                    raise LayoutError(f"{where}: unknown group {value!r}")
                read = {"category": lambda text, _: text, "rank_published": whole}.get(column, number)
                records.setdefault(indicator, {})[column] = read(value, f"{where}, {source}")
            for indicator, record in records.items():
                if set(record) != {column for name, column in fields.values() if name == indicator}:
                    raise LayoutError(f"{where}: {indicator} has only {sorted(record)}")
                parsed.add(indicator, code, None, int(period) - YEARS_BACK.get(ranking, 0), where, **record)
        return parsed

    return parse
