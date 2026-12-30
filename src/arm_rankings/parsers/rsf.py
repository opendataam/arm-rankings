"""World Press Freedom Index: one file for each edition since 2013, when the scale was turned round. Numbers have a decimal comma."""

import csv
import io
import re

from .common import LayoutError, Parsed, number, whole

# The columns were renamed in 2022, the score has the year in its name since 2025.
LAYOUTS = (("Score N", "Rank N", "EN_country"), ("Score", "Rank", "Country_EN"))


def parse(raw: bytes) -> Parsed:
    parsed = Parsed()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")  # the editions of 2025 and 2026
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=";")
    header = [re.sub(r"^Score \d{4}$", "Score", name) for name in next(reader, [])]
    layout = next((names for names in LAYOUTS if set(names) <= set(header)), None)
    if layout is None or not {"ISO", "Year (N)"} <= set(header):
        raise LayoutError(f"Unknown columns: {header}")
    score, rank, name = layout
    for cells in reader:
        if not cells:
            continue  # the lines of 2022 end with two carriage returns
        where = f"line {reader.line_num}"
        if len(cells) != len(header):
            raise LayoutError(f"{where}: {len(cells)} columns instead of {len(header)}")
        row = dict(zip(header, cells))
        parsed.add("rsf", row["ISO"], row[name].strip(), whole(row["Year (N)"], where), where, score=number(row[score].replace(",", "."), where),
                   rank_published=whole(row[rank], where))
    return parsed
