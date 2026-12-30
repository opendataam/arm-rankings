"""World Happiness Report: the data of figure 2.1, all years on one sheet. The table has names of countries without codes."""

from .common import LayoutError, Parsed, number, open_workbook, sheet_rows, whole

HEADER = ("Year", "Rank", "Country name", "Life evaluation (3-year average)", "Lower whisker", "Upper whisker")


def parse(raw: bytes) -> Parsed:
    parsed = Parsed()
    workbook = open_workbook(raw)
    if len(workbook.sheetnames) != 1:
        raise LayoutError(f"One sheet is expected: {workbook.sheetnames}")
    sheet = workbook.sheetnames[0]
    for index, row in sheet_rows(workbook, sheet, 1, HEADER):
        where = f"{sheet}!D{index}"
        parsed.add("whr", None, row["Country name"], whole(row["Year"], where), where,
                   score=number(row["Life evaluation (3-year average)"], where), rank_published=whole(row["Rank"], where),
                   score_lower=number(row["Lower whisker"], where), score_upper=number(row["Upper whisker"], where))
    return parsed
