"""Synthetic publishers: the whole pipeline runs in a temporary directory without the network."""

import io
import json
import shutil
from pathlib import Path

import duckdb
import pytest
from openpyxl import Workbook

from arm_rankings import config

GII_URL = "https://example.test/gii.csv"
VDEM_URL = "https://example.test/vdem.csv?full=true"
WHR_URL = "https://example.test/whr.xlsx"
API_URL = "https://example.test/api?date=2000:2035"
GII = (b'"GIIYR","CODE","ISO3","RANK","RANK_UB","RANK_LB","SCORE"\n2025,"Index","ARM",2,NA,NA,30.5\n2025,"Index","GEO",1,NA,NA,31\n'
       b'2026,"Index","ARM",1,2,1,32.25\n2026,"Index","GEO",2,2,1,31\n2026,"Inputs","ARM",1,2,1,40\n2026,"Outputs","ARM",1,2,1,25\n')
VDEM = b"entity,code,year,libdem_vdem__estimate_best,owid_region\nArmenia,ARM,1990,0.2,Asia\nArmenia,ARM,2025,0.371,Asia\n" \
       b"Kosovo,OWID_KOS,2025,0.45,Europe\nWorld,OWID_WRL,2025,0.4,\n"
WHR = [["Year", "Rank", "Country name", "Life evaluation (3-year average)", "Lower whisker", "Upper whisker", "Explained by: Log GDP per capita"],
       [2025, 1, "Finland", 7.764, 7.69, 7.837, 1.9], [2025, 2, "Armenia", 5.584, 5.485, 5.683, 1.6], [2024, 1, "Armenia", 5.494, None, None, None]]


def workbook(rows, title="Data") -> bytes:
    book = Workbook()
    book.active.title = title
    for row in rows:
        book.active.append(row)
    stream = io.BytesIO()
    book.save(stream)
    return stream.getvalue()


def api_answer(rows, indicator="IQ.SPI.OVRL", pages=1) -> bytes:
    """rows: ISO code, name, year, value."""
    return json.dumps([{"page": 1, "pages": pages, "lastupdated": "2026-12-16"},
                       [{"indicator": {"id": indicator, "value": "Overall score"}, "country": {"id": code[:2], "value": name},
                         "countryiso3code": code, "date": str(year), "value": value} for code, name, year, value in rows]]).encode()


class Response:
    def __init__(self, content=b"", status_code=200, headers=None):
        self.content, self.status_code, self.headers = content, status_code, headers or {}

    def json(self):
        return json.loads(self.content)


class FakeSite:
    """Stands in for http.Client; answers 304 when the ETag is current."""

    def __init__(self):
        self.files = {GII_URL: GII, VDEM_URL: VDEM, WHR_URL: workbook(WHR),
                      API_URL: api_answer([("ARM", "Armenia", 2024, 82.18), ("ARM", "Armenia", 2025, None), ("XM", "Low income", 2024, 50.0)])}

    def get(self, url, etag=None, last_modified=None, **kwargs):
        content = self.files[url]
        current = f'"{hash(content)}"'
        return Response(status_code=304) if etag == current else Response(content, headers={"ETag": current})


@pytest.fixture
def site():
    return FakeSite()


@pytest.fixture
def project(tmp_path, monkeypatch):
    """The paths of config moved to a temporary directory; code, SQL and reference tables stay in the repository."""
    root, labels = config.ROOT, config.TRANSLATIONS_DIR / "labels.csv"
    for name, value in list(vars(config).items()):
        if isinstance(value, Path) and name not in ("SQL_DIR", "REFERENCE_DIR"):
            monkeypatch.setattr(config, name, tmp_path / value.relative_to(root))
    page = {"page_url": "https://example.test/", "title": "World Bank"}
    monkeypatch.setattr(config, "DOCUMENTS", (
        {"ranking": "gii", "ext": "csv", "released": "2026-09-29", "url": GII_URL, **page},
        {"ranking": "vdem", "ext": "csv", "released": None, "url": VDEM_URL, **page},
        {"ranking": "whr", "ext": "xlsx", "released": None, "url": WHR_URL, **page},
        {"ranking": "spi", "ext": "json", "released": None, "collector": "world_bank", "url": API_URL, "requests": (API_URL,), **page}))
    config.TRANSLATIONS_DIR.mkdir(parents=True)
    shutil.copyfile(labels, config.TRANSLATIONS_DIR / "labels.csv")
    for readme in ("README.md", "README.hy.md", "README.ru.md"):
        (tmp_path / readme).write_text("<!-- stats:start -->\n<!-- stats:end -->\n", encoding="utf-8")
    return tmp_path


@pytest.fixture(scope="session")
def database():
    """The real database of the repository, when it is built."""
    if not config.DUCKDB_PATH.exists():
        pytest.skip(f"{config.DUCKDB_PATH.name} is not built")
    connection = duckdb.connect(str(config.DUCKDB_PATH), read_only=True)
    yield connection
    connection.close()
