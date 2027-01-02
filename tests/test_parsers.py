import io
import json
import zipfile

import pytest
from conftest import GII, VDEM, WHR, api_answer, workbook
from openpyxl import Workbook

from arm_rankings.collectors import collect_data360, collect_factbase, collect_odin, collect_world_bank
from arm_rankings.parsers import PARSERS, LayoutError
from arm_rankings.parsers.common import STRICT, number, open_workbook, whole
from arm_rankings.parsers.cpi import HEADER, SHEET

HDI = ("iso3,country,hdi_rank_2025,hdi_2024,hdi_2025,le_2025,gii_rank_2025,gii_2025\nARM,Armenia,76,0.807,0.811,77.5,46,0.147\n"
       "CIV,Côte d'Ivoire,157,,0.6,62,,\nZZK.WORLD,World,,0.75,0.756,73,,0.45\n")


def cpi(*rows):
    return workbook([["Historical Results"], ["EMBARGOED"], [], list(HEADER) + ["World Bank CPIA"], *rows], SHEET)


def test_hdi_has_the_place_of_the_last_year_only():
    parsed = PARSERS["hdi"](HDI.encode("cp1252"))
    assert [(value["source_code"], value["data_year"], value["score"], value["rank_published"]) for value in parsed.values if value["indicator_code"] == "hdi"] == [
        ("ARM", 2024, 0.807, None), ("ARM", 2025, 0.811, 76), ("CIV", 2025, 0.6, 157), ("ZZK.WORLD", 2024, 0.75, None), ("ZZK.WORLD", 2025, 0.756, None)]
    assert [(value["source_code"], value["indicator_code"], value["score"], value["rank_published"]) for value in parsed.values if value["indicator_code"] != "hdi"] == [
        ("ARM", "gender", 0.147, 46), ("ZZK.WORLD", "gender", 0.45, None), ("ARM", "life", 77.5, None), ("CIV", "life", 62.0, None), ("ZZK.WORLD", "life", 73.0, None)]
    assert parsed.n_source == 10 and parsed.values[2]["source_name"] == "Côte d'Ivoire"


def test_hdi_with_a_place_of_another_year_is_an_error():
    with pytest.raises(LayoutError, match="places of"):
        PARSERS["hdi"](HDI.replace("hdi_rank_2025", "hdi_rank_2024").encode("cp1252"))


def test_cpi_reads_the_history():
    parsed = PARSERS["cpi"](cpi(["Armenia", "ARM", 2016, "ECA", 33, 113, 4.01, 6, 26, 40, ""], ["Armenia", "ARM", 2025, "ECA", 46, 65, 2.3, 6, 42.2, 49.8]))
    assert parsed.values[1] == {"indicator_code": "cpi", "source_code": "ARM", "source_name": "Armenia", "data_year": 2025, "source_ref": f"{SHEET}!E6",
                                "score": 46.0, "rank_published": 65, "score_lower": 42.2, "score_upper": 49.8}


def test_changed_header_is_an_error():
    with pytest.raises(LayoutError, match="header has changed"):
        PARSERS["cpi"](workbook([[], [], [], ["Country", *HEADER[1:]]], SHEET))
    with pytest.raises(LayoutError, match="No sheet"):
        PARSERS["cpi"](workbook([HEADER], "Other"))


def test_strict_workbook_is_read():
    """Transparency International saves the strict variant of OOXML."""
    source, target = zipfile.ZipFile(io.BytesIO(cpi(["Armenia", "ARM", 2025, "ECA", 46, 65, 2.3, 6, 42.2, 49.8]))), io.BytesIO()
    with zipfile.ZipFile(target, "w") as package:
        for name in source.namelist():
            content = source.read(name)
            for strict, transitional in STRICT.items():
                content = content.replace(transitional, strict)
            package.writestr(name, content.replace(b"<workbook ", b'<workbook conformance="strict" ') if name == "xl/workbook.xml" else content)
    assert open_workbook(target.getvalue()).sheetnames == [SHEET]
    assert PARSERS["cpi"](target.getvalue()).values[0]["score"] == 46


def test_whr_has_bounds_in_the_later_years_only():
    values = PARSERS["whr"](workbook(WHR)).values
    assert [(value["source_name"], value["data_year"], value["score_lower"]) for value in values] == [
        ("Finland", 2025, 7.69), ("Armenia", 2025, 5.485), ("Armenia", 2024, None)]


def test_gii_bounds_and_unknown_index():
    values = PARSERS["gii"](GII).values
    assert (values[0]["rank_lower"], values[2]["rank_lower"], values[2]["rank_upper"]) == (None, 1, 2)
    assert {value["indicator_code"] for value in values} == {"gii", "gii_inputs", "gii_outputs"}
    with pytest.raises(LayoutError, match="unknown index"):
        PARSERS["gii"](GII.replace(b'"Inputs"', b'"Pillar"'))


def test_vdem_leaves_out_early_years_with_a_reason():
    parsed = PARSERS["vdem"](VDEM)
    assert (parsed.n_source, len(parsed.values), dict(parsed.skipped)) == (4, 3, {"years before 1991": 1})


def world_bank(rows, **kwargs):
    class Client:
        def get(self, url):
            return type("Answer", (), {"json": lambda self: json.loads(api_answer(rows, **kwargs))})()

    return collect_world_bank(Client(), {"requests": ("one",)})


def test_world_bank_answer_keeps_values_and_drops_empty_ones():
    raw = world_bank([("ARM", "Armenia", 2024, 82.1804166666667), ("ARM", "Armenia", 2025, None), ("", "Jersey", 2024, 50)])
    assert b"lastupdated" not in raw
    assert [(value["source_code"], value["source_name"], value["score"]) for value in PARSERS["spi"](raw).values] == [
        ("", "Jersey", 50.0), ("ARM", "Armenia", 82.1804166666667)]


GDP = {code: code for code in ("NY.GDP.PCAP.CD", "NY.GDP.PCAP.PP.CD", "NY.GDP.MKTP.KD.ZG", "SH.XPD.OOPC.CH.ZS", "EN.ATM.PM25.MC.M3")}


def test_a_last_year_that_few_countries_have_reported_is_left_out():
    payments = {"SH.XPD.OOPC.CH.ZS": 20.0}
    rows = [[code, code, "2023", payments] for code in ("ARM", "GEO", "EST")] + [["EST", "EST", "2024", payments]]
    parsed = PARSERS["gdp"](json.dumps({"indicators": GDP, "rows": rows}).encode())
    assert [(value["indicator_code"], value["data_year"]) for value in parsed.values] == [("oop", 2023)] * 3
    assert parsed.n_source == 4 and sum(parsed.skipped.values()) == 1


def test_open_data_inventory_asks_for_every_open_edition():
    class Client:
        def get(self, url):
            return type("Answer", (), {"json": lambda self: [{"useId": 11, "year": 2026, "isLive": True}, {"useId": 12, "year": 2028, "isLive": False}]})()

        def post(self, url, body):
            assert (url, body) == ("base/GetRanking/11", {})
            return type("Answer", (), {"json": lambda self: [{"countryCode": "ARM", "countryName": "Armenia", "rowTotalSubscore": 65.0, "rank": 77}]})()

    values = PARSERS["odin"](collect_odin(Client(), {"requests": ("base",)})).values
    assert [(value["source_code"], value["data_year"], value["score"], value["rank_published"]) for value in values] == [("ARM", 2026, 65.0, 77)]


def test_human_capital_takes_both_sexes_together():
    raw = b"wbcountryname,iso3c,year,hcip_mf,hcip_m\nArmenia,ARM,2025,223.6,228.5\nArmenia,ARM,2010,,\n"
    assert [(value["source_code"], value["data_year"], value["score"]) for value in PARSERS["hcip"](raw).values] == [("ARM", 2025, 223.6)]


def test_gdp_has_two_indicators():
    answer = {"indicators": GDP, "rows": [["ARM", "Armenia", "2025", {"NY.GDP.PCAP.CD": 9495.4, "NY.GDP.PCAP.PP.CD": 24731.9}],
                                          ["XD", "High income", "2025", {"NY.GDP.PCAP.CD": 50000}]]}
    assert [(value["indicator_code"], value["source_code"], value["data_year"], value["score"]) for value in PARSERS["gdp"](json.dumps(answer).encode()).values] == [
        ("gdp_nominal", "ARM", 2025, 9495.4), ("gdp_ppp", "ARM", 2025, 24731.9), ("gdp_nominal", "XD", 2025, 50000.0)]


def test_world_bank_errors_are_not_data():
    with pytest.raises(ValueError, match="one page"):
        world_bank([("ARM", "Armenia", 2024, 1)], pages=2)
    with pytest.raises(LayoutError, match="Indicators"):
        PARSERS["spi"](world_bank([("ARM", "Armenia", 2024, 1)], indicator="IQ.OTHER"))


@pytest.mark.parametrize("value, expected", [("0.811", 0.811), (46, 46.0), ("NA", None), ("", None), (None, None), ("-2.5e-3", -0.0025)])
def test_numbers(value, expected):
    assert number(value, "cell") == expected


@pytest.mark.parametrize("value", ["12 34", "1,5", "..", "0.8*"])
def test_doubtful_numbers_are_errors(value):
    with pytest.raises(LayoutError, match="not a number"):
        number(value, "cell")


def test_a_place_is_a_whole_number():
    assert whole("76", "cell") == 76
    with pytest.raises(LayoutError, match="whole"):
        whole(76.5, "cell")


def data360(*rows):
    return json.dumps({"rows": rows}).encode()


def test_freedom_in_the_world_is_dated_by_the_year_it_describes():
    parsed = PARSERS["fiw"](data360(["ARM", "2026", {"FH_FIW_TOTAL 0_TO_100": "54", "FH_FIW_STATUS CAT": "PF"}]))
    assert parsed.values == [{"indicator_code": "fiw", "source_code": "ARM", "source_name": "", "data_year": 2025, "source_ref": "ARM, 2026",
                              "score": 54.0, "category": "PF"}]


@pytest.mark.parametrize("ranking, values, message", [
    ("fiw", {"FH_FIW_TOTAL 0_TO_100": "54", "FH_FIW_STATUS CAT": "?"}, "unknown group"), ("fiw", {"FH_FIW_TOTAL 0_TO_100": "54"}, "has only"),
    ("obs", {"IBP_OBS_OBI 0_TO_100": "60", "IBP_OBS_RANK RANK": "41.5"}, "not a whole number"), ("egdi", {"UN_EGDI_OSI 0_TO_1": "0.8"}, "unknown value")])
def test_unexpected_answers_of_data360_are_errors(ranking, values, message):
    with pytest.raises(LayoutError, match=message):
        PARSERS[ranking](data360(["ARM", "2023", values]))


def test_tourism_repeats_its_score_under_another_unit():
    parsed = PARSERS["ttdi"](data360(["ARM", "2024", {"WEF_TTDI_TTDI IX": "3.73", "WEF_TTDI_TTDI RANK": "72", "WEF_TTDI_TTDI SCORE": "3.73"}]))
    assert [(value["score"], value["rank_published"]) for value in parsed.values] == [(3.73, 72)]


class Pages:
    """Data360 answers in pages."""

    def __init__(self, records, size=2):
        self.records, self.size, self.urls = records, size, []

    def get(self, url):
        self.urls.append(url)
        start = int(url.rsplit("skip=", 1)[1])
        content = {"count": len(self.records), "value": self.records[start:start + self.size]}
        return type("Answer", (), {"json": lambda _: content})()


def record(area, year, value, **other):
    return {"REF_AREA": area, "TIME_PERIOD": year, "INDICATOR": "UN_EGDI_EGDI", "UNIT_MEASURE": "0_TO_1", "OBS_VALUE": value, "SEX": "_Z", **other}


def test_data360_is_read_to_the_last_page():
    site = Pages([record("GEO", "2024", "0.77923"), record("ARM", "2024", "0.84217"), record("ARM", "2022", "0.7364")])
    raw = collect_data360(site, {"requests": ("https://example.test/data?INDICATOR=UN_EGDI_EGDI",)})
    assert [url[-6:] for url in site.urls] == ["skip=0", "skip=2"]
    assert [(value["source_code"], value["data_year"], value["score"]) for value in PARSERS["egdi"](raw).values] == [
        ("ARM", 2022, 0.7364), ("ARM", 2024, 0.84217), ("GEO", 2024, 0.77923)]


def test_a_breakdown_or_a_second_value_of_data360_is_an_error():
    document = {"requests": ("https://example.test/data?INDICATOR=UN_EGDI_EGDI",)}
    with pytest.raises(ValueError, match="breakdown"):
        collect_data360(Pages([record("ARM", "2024", "0.8", SEX="F")]), document)
    with pytest.raises(ValueError, match="two values"):
        collect_data360(Pages([record("ARM", "2024", "0.8"), record("ARM", "2024", "0.9")]), document)


FACTBASE = """<p>Budget</p><script type="application/json" id="metricData">{"slug": "obi", "name": "Open Budget Index", "source": "IBP",
"years": [2023, 2024, 2025], "countries": [{"code": "JOR", "name": "Jordan", "values": [59.8, null, 62.37]}, {"code": "ARM", "name": "Armenia", "values": [60.08, null, 62.84]}]}</script>"""


def test_factbase_gives_only_the_edition_that_data360_does_not_have():
    page = lambda text: type("Site", (), {"get": lambda _, url: type("Answer", (), {"text": text})()})()
    document = {"requests": ("https://example.test/charts/obi/",)}
    parsed = PARSERS["obs"](collect_factbase(page(FACTBASE), document))
    assert [(value["source_code"], value["data_year"], value["score"], value.get("rank_published")) for value in parsed.values] == [
        ("ARM", 2025, 62.84, None), ("JOR", 2025, 62.37, None)]
    assert parsed.n_source == 4 and sum(parsed.skipped.values()) == 2
    with pytest.raises(ValueError, match="0 tables"):
        collect_factbase(page("<p>Budget</p>"), document)


RSF_OLD = "\ufeffYear (N);ISO;Rank N;Score N;Rank N-1;FR_country;EN_country\r\n2021;ARM;63;71,17;61;Arménie;Armenia\r\n"
RSF_NEW = "ISO;Score 2026;Rank;Country_FR;Country_EN;Year (N);Rank N-1\r\r\nARM;67,02;50;Arménie;Armenia;2026;34\r\r\n"


def test_press_freedom_in_both_layouts():
    values = PARSERS["rsf"](RSF_OLD.encode("utf-8")).values + PARSERS["rsf"](RSF_NEW.encode("cp1252")).values
    assert [(value["source_code"], value["source_name"], value["data_year"], value["score"], value["rank_published"]) for value in values] == [
        ("ARM", "Armenia", 2021, 71.17, 63), ("ARM", "Armenia", 2026, 67.02, 50)]
    with pytest.raises(LayoutError, match="Unknown columns"):
        PARSERS["rsf"](RSF_NEW.replace("Rank;", "Place;").encode("cp1252"))


def sdg(places):
    book = Workbook()
    book.active.title = "Backdated SDG Index"
    for row in (["id", "country", "year", "indexreg_", "sdgi_s", "n_sdg1_wpc"], ["ARM", "Armenia", 2014, "E", 71.1, 9], ["ARM", "Armenia", 2015, "E", 71.2, 9]):
        book.active.append(row)
    sheet = book.create_sheet("Backdated - Ranks over time")
    for row in places:
        sheet.append(row)
    stream = io.BytesIO()
    book.save(stream)
    return stream.getvalue()


def test_sdg_joins_scores_and_places():
    parsed = PARSERS["sdg"](sdg([["country Code ISO3", "country", "2015 sdgi_r"], ["ARM", "Armenia", 55]]))
    assert [(value["data_year"], value["score"], value["rank_published"]) for value in parsed.values] == [(2014, 71.1, None), (2015, 71.2, 55)]
    with pytest.raises(LayoutError, match="places without a score"):
        PARSERS["sdg"](sdg([["country Code ISO3", "country", "2016 sdgi_r"], ["ARM", "Armenia", 58]]))
    with pytest.raises(LayoutError, match="header has changed"):
        PARSERS["sdg"](sdg([["country Code ISO3", "country", "Rank"], ["ARM", "Armenia", 55]]))


def test_epi_has_the_change_as_an_indicator_of_its_own():
    parsed = PARSERS["epi"](workbook([["iso", "country", "EPI.new", "HLT.new", "EPI.chg", "EPI.rank"], ["ARM", "Armenia", 43.05, 43.63, 3.01, 75]], "data"))
    assert [(value["indicator_code"], value["data_year"], value["score"], value.get("rank_published")) for value in parsed.values] == [
        ("epi", 2026, 43.05, 75), ("epi_change", 2026, 3.01, None)]
