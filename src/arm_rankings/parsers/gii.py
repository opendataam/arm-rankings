"""Global Innovation Index: places and scores of all economies in every edition since 2020, with the bounds of the place since 2021."""

from .common import LayoutError, Parsed, number, read_csv, whole

CODES = {"Index": "gii", "Inputs": "gii_inputs", "Outputs": "gii_outputs"}


def parse(raw: bytes) -> Parsed:
    parsed = Parsed()
    for line, row in read_csv(raw, ("GIIYR", "CODE", "ISO3", "RANK", "RANK_UB", "RANK_LB", "SCORE")):
        where = f"line {line}"
        if row["CODE"] not in CODES:
            raise LayoutError(f"{where}: unknown index {row['CODE']!r}")
        parsed.add(CODES[row["CODE"]], row["ISO3"], None, whole(row["GIIYR"], where), where, score=number(row["SCORE"], where),
                   rank_published=whole(row["RANK"], where), rank_lower=whole(row["RANK_LB"], where), rank_upper=whole(row["RANK_UB"], where))
    return parsed
