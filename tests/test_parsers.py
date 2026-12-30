import io
import json
import zipfile

import pytest
from conftest import GII, VDEM, WHR, api_answer, workbook

from arm_rankings.collectors import collect_world_bank
from arm_rankings.parsers import PARSERS, LayoutError
from arm_rankings.parsers.common import STRICT, number, open_workbook, whole
from arm_rankings.parsers.cpi import HEADER, SHEET

HDI = "iso3,country,hdi_rank_2025,hdi_2024,hdi_2025,le_2025\nARM,Armenia,76,0.807,0.811,77.5\nCIV,Côte d'Ivoire,157,,0.6,62\nZZK.WORLD,World,,0.75,0.756,73\n"


def cpi(*rows):
    return workbook([["Historical Results"], ["EMBARGOED"], [], list(HEADER) + ["World Bank CPIA"], *rows], SHEET)


def test_hdi_has_the_place_of_the_last_year_only():
    parsed = PARSERS["hdi"](HDI.encode("cp1252"))
    assert [(value["source_code"], value["data_year"], value["score"], value["rank_published"]) for value in parsed.values] == [
        ("ARM", 2024, 0.807, None), ("ARM", 2025, 0.811, 76), ("CIV", 2025, 0.6, 157), ("ZZK.WORLD", 2024, 0.75, None), ("ZZK.WORLD", 2025, 0.756, None)]
    assert parsed.n_source == 5 and parsed.values[2]["source_name"] == "Côte d'Ivoire"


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
