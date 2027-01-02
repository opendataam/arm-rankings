from pathlib import Path

NAME = "arm_rankings"
REPOSITORY = "opendataam/arm-rankings"

ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = ROOT / "sql"
DOCS_DIR = ROOT / "docs"
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
FILES_DIR = RAW_DIR / "files"
LOCAL_DIR = RAW_DIR / "local"  # files whose terms do not let this project publish them: not in git, not in a release
CATALOG_DIR = DATA_DIR / "catalog"
TRANSLATIONS_DIR = DATA_DIR / "translations"
PARQUET_DIR = DATA_DIR / "parquet"
RELEASE_DIR = DATA_DIR / "release"
CACHE_DIR = DATA_DIR / "cache"
DUCKDB_PATH = DATA_DIR / f"{NAME}.duckdb"
ZSTD_PATH = DATA_DIR / f"{NAME}.duckdb.zst"
SHARE_ALIKE_PATH = DATA_DIR / f"{NAME}-vdem-cc-by-sa.parquet"

LANGS = ("en", "hy", "ru")
SOURCE_URL = "https://github.com/opendataam/arm-rankings"
REFERENCE_DIR = DATA_DIR / "reference"
WORLD_BANK = "https://api.worldbank.org/v2/country/all/indicator"
DATA360 = "https://data360api.worldbank.org/data360/data"
RSF = "https://rsf.org/sites/default/files/import_classement"


def world_bank(source: int, indicators: tuple, dates: str | None = None) -> dict:
    """A document of the World Bank API: several indicators of one source, asked for in small requests (see collectors.py)."""
    query = f"?format=json&source={source}&per_page=30000" + (f"&date={dates}" if dates else "")
    requests = tuple(f"{WORLD_BANK}/{';'.join(indicators[start:start + 3])}{query}" for start in range(0, len(indicators), 3))
    return {"ext": "json", "collector": "world_bank", "url": requests[0], "requests": requests}


def data360(database: str, *indicators: str) -> dict:
    """A document of the World Bank Data360 API, which republishes the indexes of other organisations."""
    requests = tuple(f"{DATA360}?DATABASE_ID={database}&INDICATOR={indicator}" for indicator in indicators)
    return {"ext": "json", "collector": "data360", "url": requests[0], "requests": requests,
            "page_url": f"https://data360.worldbank.org/en/dataset/{database}"}


WGI = tuple(f"GOV_WGI_{code}.SC{bound}" for code in ("CC", "GE", "PV", "RL", "RQ", "VA") for bound in ("", "_LB", "_UB"))
# the document of GDP per capita holds three more rankings of the World Development Indicators
WDI = ("NY.GDP.PCAP.CD", "NY.GDP.PCAP.PP.CD", "NY.GDP.MKTP.KD.ZG", "SH.XPD.OOPC.CH.ZS", "EN.ATM.PM25.MC.M3")
FACTBASE = "https://www.factbase.org/charts/ibp_obs_open_budget_index/"
ODIN = "https://odin-aim.akroninc.net/api/api/client"  # the interface behind the tables of odin.opendatawatch.com
LPI = tuple(f"LP.LPI.OVRL.{code}" for code in ("XQ", "XQ.LB", "XQ.UB", "RK", "RK.LB", "RK.UB"))
B_READY = tuple(f"IC.BRE.{code}.OS" for code in ("BE", "BI", "BL", "DR", "FS", "IT", "LB", "MC", "TX", "US"))
# One document for each ranking, or for several of them (hdi, gdp): an indicator knows its ranking. `ranking` is the code in
# data/reference/rankings.csv and the name of the parser, `released` is the day
# on which the publisher released it (None when the publisher does not say). A new year usually has a new address: add a line, keep the
# old one, and the previous edition stays in the database (docs/en/maintenance.md).
DOCUMENTS = (
    {"ranking": "hdi", "ext": "csv", "released": "2026-12-04",
     "url": "https://hdr.undp.org/sites/default/files/2026_HDR/HDR26_Composite_indices_complete_time_series.csv",
     "page_url": "https://hdr.undp.org/data-center/documentation-and-downloads",
     "title": "Human Development Report 2026: composite indices, complete time series"},
    {"ranking": "cpi", "ext": "xlsx", "released": "2026-02-10",
     "url": "https://images.transparencycdn.org/images/CPI2025_Results.xlsx", "page_url": "https://www.transparency.org/en/cpi/2025",
     "title": "Corruption Perceptions Index 2025: full data set"},
    {"ranking": "gii", "ext": "csv", "released": "2026-09-29",
     "url": "https://www.wipo.int/gii-ranking/data/model_pageone_2026.csv", "page_url": "https://www.wipo.int/gii-ranking/en/",
     "title": "Global Innovation Index 2026: ranks and scores of the economies since 2020"},
    {"ranking": "wgi", "released": "2026-09-25", **world_bank(3, WGI),
     "page_url": "https://www.worldbank.org/en/publication/worldwide-governance-indicators",
     "title": "Worldwide Governance Indicators 2026: governance scores with their margins"},
    {"ranking": "whr", "ext": "xlsx", "released": None,
     "url": "https://files.worldhappiness.report/WHR26_Data_Figure_2.1.xlsx", "page_url": "https://www.worldhappiness.report/data-sharing/",
     "title": "World Happiness Report 2026: data for figure 2.1"},
    {"ranking": "vdem", "ext": "csv", "released": None,
     "url": "https://ourworldindata.org/grapher/liberal-democracy-index.csv?csvType=full&useColumnShortNames=true",
     "page_url": "https://ourworldindata.org/grapher/liberal-democracy-index",
     "title": "V-Dem dataset, version 16: liberal democracy index, prepared by Our World in Data"},
    {"ranking": "lpi", "released": None, **world_bank(66, LPI),
     "page_url": "https://datacatalog.worldbank.org/search/dataset/0038649",
     "title": "Logistics Performance Index: overall scores and ranks"},
    {"ranking": "spi", "released": None, **world_bank(2, ("IQ.SPI.OVRL",), "2000:2035"),
     "page_url": "https://www.worldbank.org/en/programs/statistical-performance-indicators",
     "title": "Statistical Performance Indicators: overall scores"},
    {"ranking": "bready", "released": None, **world_bank(2, B_READY, "2000:2035"),
     "page_url": "https://www.worldbank.org/en/businessready",
     "title": "Business Ready 2025: scores of the ten topics"},
    {"ranking": "egdi", "released": None, **data360("UN_EGDI", "UN_EGDI_EGDI"),
     "title": "UN E-Government Survey: E-Government Development Index"},
    {"ranking": "obs", "released": None, **data360("IBP_OBS", "IBP_OBS_OBI", "IBP_OBS_RANK"),
     "title": "Open Budget Survey: budget transparency scores and ranks"},
    # The edition of 2025 is not in Data360 yet, and the site of the publisher refuses automated requests. Take this line off when
    # Data360 has it: a later download of this page would replace the places of the publisher.
    {"ranking": "obs", "ext": "json", "collector": "factbase", "released": None, "url": FACTBASE, "requests": (FACTBASE,), "page_url": FACTBASE,
     "title": "Open Budget Survey 2025: budget transparency scores, table of Factbase (GINC)"},
    {"ranking": "fiw", "released": None, **data360("FH_FIW", "FH_FIW_TOTAL", "FH_FIW_STATUS"),
     "title": "Freedom in the World: total scores and status"},
    *({"ranking": "rsf", "ext": "csv", "released": None, "url": f"{RSF}/{year}.csv", "page_url": f"https://rsf.org/en/index?year={year}",
       "title": f"World Press Freedom Index {year}"} for year in range(2013, 2027)),
    {"ranking": "sdg", "ext": "xlsx", "released": None,
     "url": "https://dashboards.sdgindex.org/static/downloads/database_2026.xlsx", "page_url": "https://dashboards.sdgindex.org/downloads",
     "title": "Sustainable Development Report 2026: database of the SDG Index"},
    {"ranking": "epi", "ext": "xlsx", "released": "2026-07-09",
     "url": "https://epi.yale.edu/sites/default/files/2026-09/epi2026results2026-07-07.xlsx", "page_url": "https://epi.yale.edu/2026/downloads",
     "title": "Environmental Performance Index 2026: results"},
    {"ranking": "ttdi", "released": None, **data360("WEF_TTDI", "WEF_TTDI_TTDI"),
     "title": "Travel and Tourism Development Index 2024: scores and ranks"},
    {"ranking": "gdp", "released": None, **world_bank(2, WDI, "1990:2035"),
     "page_url": "https://datacatalog.worldbank.org/search/dataset/0037712",
     "title": "World Development Indicators: GDP per capita and its growth, payments for health, air pollution"},
    # the World Development Indicators (HD_HCIP_OVRL_TO) have an older version with other scores
    {"ranking": "hcip", "ext": "csv", "released": "2026-10-30",
     "url": "https://datacatalogfiles.worldbank.org/ddh-published/0067030/DR0096251/hci_plus_index_panel.csv",
     "page_url": "https://datacatalog.worldbank.org/search/dataset/0067030", "title": "Human Capital Index Plus: scores and their components"},
    {"ranking": "inform", "released": None, **data360("DRMKC_INFORM", "INFORM_OVRL"),
     "title": "INFORM Risk Index: overall scores"},
    {"ranking": "odin", "ext": "json", "collector": "odin", "released": "2026-12-09", "url": f"{ODIN}/GetRanking", "requests": (ODIN,),
     "page_url": "https://odin.opendatawatch.com/rankings", "title": "Open Data Inventory: overall scores and ranks of all editions"},
)

USER_AGENT = "arm-rankings-collector/0.1 (open data research; python-requests)"
HTTP_TIMEOUT = 120
HTTP_RETRIES = 4
HTTP_DELAY = 0.5
FETCH_WORKERS = 4  # documents downloaded at the same time, nearly all of them from different sites

LM_STUDIO_URL = "http://127.0.0.1:1234/v1"
LM_STUDIO_MODEL = "translategemma-12b-it"
LM_STUDIO_WORKERS = 4  # not more than the parallel slots of the loaded model
