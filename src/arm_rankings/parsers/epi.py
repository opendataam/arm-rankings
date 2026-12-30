"""Environmental Performance Index: score and place of one edition, and how the score has changed over ten years by the same method."""

from .common import LayoutError, Parsed, number, open_workbook, whole

SHEET, COLUMNS = "data", ("iso", "country", "EPI.new", "EPI.chg", "EPI.rank")


def parser(edition: int):
    def parse(raw: bytes) -> Parsed:
        parsed, workbook = Parsed(), open_workbook(raw)
        if SHEET not in workbook.sheetnames:
            raise LayoutError(f"No sheet {SHEET!r}, there are {workbook.sheetnames}")
        sheet = workbook[SHEET]
        sheet.reset_dimensions()
        rows = sheet.iter_rows(values_only=True)
        header = list(next(rows, ()))
        if [name for name in COLUMNS if header.count(name) != 1]:
            raise LayoutError(f"{SHEET}: the header has changed: {header[:10]}")
        at = {name: header.index(name) for name in COLUMNS}
        for index, cells in enumerate(rows, 2):
            row, where = {name: cells[at[name]] for name in COLUMNS}, f"{SHEET}, row {index}"
            if row["iso"] is None:
                continue
            parsed.add("epi", row["iso"], row["country"], edition, where, score=number(row["EPI.new"], where), rank_published=whole(row["EPI.rank"], where))
            parsed.add("epi_change", row["iso"], row["country"], edition, where, score=number(row["EPI.chg"], where))
        return parsed

    return parse
