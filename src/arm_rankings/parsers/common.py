"""Shared by the parsers: the result, strict numbers, tables with a fixed header."""

import csv
import io
import re
import zipfile
from collections import Counter
from dataclasses import dataclass, field

import openpyxl

NUMBER = re.compile(r"-?\d+(\.\d+)?([eE]-?\d+)?")
FIELDS = ("score", "score_lower", "score_upper", "rank_published", "rank_lower", "rank_upper", "category")
STRICT = {b"http://purl.oclc.org/ooxml/spreadsheetml/main": b"http://schemas.openxmlformats.org/spreadsheetml/2006/main",
          b"http://purl.oclc.org/ooxml/officeDocument/relationships": b"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


class LayoutError(ValueError):
    """The file differs from what the parser knows: look at it, do not guess."""


@dataclass
class Parsed:
    """`n_source` is the number of values in the file; each of them is in `values` or is counted in `skipped` with a reason."""

    n_source: int = 0
    values: list[dict] = field(default_factory=list)
    skipped: Counter = field(default_factory=Counter)

    def add(self, indicator: str, code: str | None, name: str | None, year: int, source_ref: str, **numbers) -> None:
        unknown = set(numbers) - set(FIELDS)
        if unknown:
            raise LayoutError(f"Unknown fields: {sorted(unknown)}")
        self.n_source += 1
        self.values.append({"indicator_code": indicator, "source_code": code or "", "source_name": name or "", "data_year": year,
                            "source_ref": source_ref, **numbers})


def number(value, where: str) -> float | None:
    """A published number. An empty cell and NA are None, everything else that is not a number is an error."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if text in ("", "NA"):
        return None
    if not NUMBER.fullmatch(text):
        raise LayoutError(f"{where}: not a number: {value!r}")
    return float(text)


def whole(value, where: str) -> int | None:
    result = number(value, where)
    if result is None:
        return None
    if result != int(result):
        raise LayoutError(f"{where}: not a whole number: {value!r}")
    return int(result)


def read_csv(raw: bytes, required: tuple, encoding: str = "utf-8-sig") -> list[tuple[int, dict]]:
    """Rows with their line numbers. A row of another length and a missing column are errors."""
    reader = csv.reader(io.StringIO(raw.decode(encoding), newline=""))
    header = next(reader, [])
    missing = [name for name in required if name not in header]
    if missing:
        raise LayoutError(f"The table has no columns {missing}")
    rows = []
    for row in reader:
        if len(row) != len(header):
            raise LayoutError(f"Line {reader.line_num}: {len(row)} columns instead of {len(header)}")
        rows.append((reader.line_num, dict(zip(header, row))))
    return rows


def open_workbook(raw: bytes) -> openpyxl.Workbook:
    """A workbook for reading in a stream. Excel can save the strict variant of OOXML, whose namespaces openpyxl does not know."""
    source = zipfile.ZipFile(io.BytesIO(raw))
    if b'conformance="strict"' in source.read("xl/workbook.xml"):
        target = io.BytesIO()
        with zipfile.ZipFile(target, "w") as package:
            for name in source.namelist():
                if name.startswith(("xl/charts", "xl/drawings", "customXml")):
                    continue
                content = source.read(name)
                for strict, transitional in STRICT.items():
                    content = content.replace(strict, transitional)
                package.writestr(name, content)
        raw = target.getvalue()
    return openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)


def sheet_rows(workbook: openpyxl.Workbook, name: str, header_row: int, header: tuple) -> list[tuple[int, dict]]:
    """Rows below the header as dictionaries, with their numbers. The first columns must be exactly those of `header`."""
    if name not in workbook.sheetnames:
        raise LayoutError(f"No sheet {name!r}, there are {workbook.sheetnames}")
    sheet = workbook[name]
    sheet.reset_dimensions()
    rows = []
    for index, row in enumerate(sheet.iter_rows(max_col=len(header), values_only=True), 1):
        row = tuple(row) + (None,) * (len(header) - len(row))
        if index == header_row and row != header:
            raise LayoutError(f"{name}: the header has changed: {row}")
        if index > header_row and any(value not in (None, "") for value in row):
            rows.append((index, dict(zip(header, row))))
    return rows
