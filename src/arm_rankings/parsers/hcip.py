"""Human Capital Index Plus: one line for each economy and year. Only the total for both sexes is loaded, not its parts."""

from .common import Parsed, number, read_csv, whole


def parse(raw: bytes) -> Parsed:
    parsed = Parsed()
    for line, row in read_csv(raw, ("iso3c", "wbcountryname", "year", "hcip_mf")):
        where = f"line {line}"
        score = number(row["hcip_mf"], where)
        if score is not None:
            parsed.add("hcip", row["iso3c"], row["wbcountryname"], whole(row["year"], where), where, score=score)
    return parsed
