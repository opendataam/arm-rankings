"""Checks of the built database; skipped until `make build`."""

import re

import pytest

from arm_rankings import config

# Read by eye in the files and on the pages of the publishers: score, place, number of countries.
KNOWN = [
    ("hdi", "ARM", 1990, 0.676, 57, 145), ("hdi", "ARM", 2025, 0.811, 76, 193), ("hdi", "GEO", 2025, 0.854, None, 193),
    ("cpi", "ARM", 2012, 34, 105, None), ("cpi", "ARM", 2025, 46, 65, 182), ("cpi", "DNK", 2025, 89, 1, 182),
    ("gii", "ARM", 2020, 32.639415720815, 61, 131), ("gii", "ARM", 2026, 31.6112333732277, 59, 139), ("gii_outputs", "ARM", 2022, None, 73, 132),
    ("whr", "ARM", 2011, 4.474, 122, None), ("whr", "ARM", 2025, 5.584, 89, 147), ("whr", "FIN", 2025, 7.764, 1, 147),
    ("lpi", "ARM", 2007, None, 131, 150), ("lpi", "ARM", 2023, 2.5, 97, 139), ("spi", "ARM", 2024, 82.1804166666667, 55, 188),
    ("bready_be", "ARM", 2025, 95.9541859567901, None, 100), ("bready_bi", "ARM", 2025, 39.1734529560617, None, 100),
    ("wgi_cc", "ARM", 2025, 50.3113586, 94, 215), ("wgi_va", "ARM", 2025, 59.9386779, 97, 208), ("vdem_libdem", "ARM", 2025, 0.371, 86, 179),
    ("vdem_libdem", "EST", 2025, 0.837, None, 179),
    ("egdi", "ARM", 2022, 0.7364, 64, 193), ("egdi", "ARM", 2024, 0.84217, 48, 193), ("obs", "ARM", 2021, 61.301887, 33, 120), ("obs", "ARM", 2023, 60.084112, 41, 125), ("obs", "ARM", 2025, 62.84, 16, 81),
    ("fiw", "ARM", 2012, 42, None, None), ("fiw", "ARM", 2025, 54, None, None), ("rsf", "ARM", 2013, 71.96, 74, 179), ("rsf", "ARM", 2025, 73.96, 34, 180),
    ("rsf", "ARM", 2026, 67.02, 50, 180), ("sdg", "ARM", 2015, None, 55, 169), ("sdg", "ARM", 2025, 75.10196609795433, 47, 169), ("epi", "ARM", 2026, 43.05, 75, 177),
    ("gdp_nominal", "ARM", 2020, None, 126, 210), ("gdp_nominal", "ARM", 2025, None, 97, 198), ("gdp_ppp", "ARM", 2025, None, 89, 194),
    ("gender", "ARM", 2010, 0.339, 63, 157), ("gender", "ARM", 2025, 0.147, 46, 181), ("gender", "DNK", 2025, None, 1, 181), ("life", "ARM", 2020, 68.89, 129, 195),
    ("life", "ARM", 2025, 76.012, 79, 195), ("growth", "ARM", 2022, None, 11, 209), ("growth", "ARM", 2025, None, 16, 198), ("hcip", "ARM", 2015, None, 62, 139),
    ("hcip", "ARM", 2025, None, 51, 161), ("oop", "ARM", 2023, 80.47196198, 192, 192), ("pm25", "ARM", 2023, 28.5532304553511, 149, 200),
    ("inform", "ARM", 2025, 3.4, 83, 191), ("odin", "ARM", 2015, 53, 9, 125), ("odin", "ARM", 2024, 61, 78, 197), ("odin", "ARM", 2026, 65, 77, 197),
    ("epi_change", "ARM", 2026, 3.01, None, 177), ("ttdi", "ARM", 2024, 3.731957, 72, 119), ("ttdi", "EST", 2024, 4.275716, None, 119),
]


@pytest.mark.parametrize("indicator, country, year, score, rank, n_countries", KNOWN)
def test_known_values(database, indicator, country, year, score, rank, n_countries):
    release, loaded = database.execute("""SELECT release, ranking_code IN (SELECT ranking_code FROM meta_document)
        FROM dim_ranking JOIN dim_indicator USING (ranking_code) WHERE indicator_code = ?""", [indicator]).fetchone()
    if release != "open" and not loaded:
        pytest.skip("the ranking is not in a released database, or its files are not published with the code")
    found = database.execute("""SELECT score, rank, n_countries FROM v_observation_latest
        WHERE indicator_code = ? AND country_code = ? AND data_year = ?""", [indicator, country, year]).fetchone()
    assert found is not None
    assert all(expected is None or value == expected for value, expected in zip(found, (score, rank, n_countries))), found


def test_margins_of_governance(database):
    assert database.execute("""SELECT data_year, round(score_lower, 1), round(score_upper, 1), margin_level FROM v_observation_latest
        WHERE indicator_code = 'wgi_cc' AND country_code = 'ARM' AND data_year IN (2012, 2025) ORDER BY 1""").fetchall() == [
        (2012, 29.7, 41.6, 90), (2025, 43.9, 56.7, 90)]


def test_only_a_value_with_a_unit_has_no_limit(database):
    assert database.execute("SELECT indicator_code FROM dim_indicator WHERE unit IS NULL AND (scale_min IS NULL OR scale_max IS NULL)").fetchall() == []
    assert database.execute("SELECT indicator_code, unit, scale_max FROM dim_indicator WHERE unit IS NOT NULL ORDER BY 1").fetchall() == [
        ("gdp_nominal", "usd", None), ("gdp_ppp", "intl_usd", None), ("growth", "percent", None), ("life", "years", None),
        ("oop", "percent", 100), ("pm25", "ug_m3", None)]


def test_the_first_place_has_the_lowest_value_where_lower_is_better(database):
    assert [code for code, in database.execute("SELECT indicator_code FROM dim_indicator WHERE lower_is_better ORDER BY 1").fetchall()] == ["gender", "inform", "oop", "pm25"]
    assert database.execute("""SELECT DISTINCT indicator_code FROM v_observation_latest GROUP BY indicator_code, data_year, lower_is_better
        HAVING NOT lower_is_better AND min(score) FILTER (rank_computed = 1) < max(score) OR lower_is_better AND max(score) FILTER (rank_computed = 1) > min(score)""").fetchall() == []


def test_groups_of_countries_are_not_in_the_list(database):
    """The groups by income come without an ISO code, like some territories, and would take places of their own."""
    assert database.execute("""SELECT DISTINCT v_observation_latest.country_code FROM v_observation_latest JOIN country_alias a
        ON a.ranking_code = 'gdp' AND a.source_code = v_observation_latest.country_code
        WHERE v_observation_latest.ranking_code IN ('gdp', 'growth', 'oop', 'pm25', 'hcip')""").fetchall() == []


def test_places_are_not_computed_against_the_terms(database):
    assert database.execute("""SELECT DISTINCT indicator_code FROM v_observation JOIN dim_ranking USING (ranking_code)
        WHERE NOT computes_place AND (rank IS DISTINCT FROM rank_published OR rank_source = 'computed')""").fetchall() == []


def test_no_failed_checks(database):
    assert database.execute("SELECT check_name, details FROM qc_summary WHERE status = 'ERROR'").fetchall() == []


def test_every_warning_is_explained(database):
    warnings = [name for name, in database.execute("SELECT check_name FROM qc_summary WHERE status = 'WARN'").fetchall()]
    for lang in config.LANGS:
        text = (config.DOCS_DIR / lang / "data_quality.md").read_text(encoding="utf-8")
        assert [name for name in warnings if text.count(f"`{name}`") < 2] == [], lang


def test_everything_is_documented(database):
    assert database.execute("SELECT table_name FROM duckdb_tables() WHERE comment IS NULL").fetchall() == []
    assert database.execute("SELECT view_name FROM duckdb_views() WHERE NOT internal AND comment IS NULL").fetchall() == []
    assert database.execute("""SELECT table_name, column_name FROM duckdb_columns() JOIN duckdb_tables() USING (table_name)
        WHERE duckdb_columns.comment IS NULL""").fetchall() == []


def test_names_exist_in_three_languages(database):
    for table in ("dim_ranking", "dim_indicator", "dim_country"):
        assert database.execute(f"SELECT name_en FROM {table} WHERE name_hy IS NULL OR name_ru IS NULL").fetchall() == [], table


def test_latest_view_has_one_file_for_each_year(database):
    assert database.execute("""SELECT count(*) FROM (SELECT 1 FROM v_observation_latest
        GROUP BY indicator_code, data_year HAVING count(DISTINCT file_id) > 1 OR count(*) > count(DISTINCT country_code))""").fetchone() == (0,)


def test_latin_and_cyrillic_do_not_get_into_armenian_names(database):
    assert database.execute("SELECT name_hy FROM dim_country WHERE NOT regexp_full_match(name_hy, '[\u0531-\u0587 ’՚()-]+')").fetchall() == []


def test_examples_of_the_guides_work(database):
    guides = [config.ROOT / name for name in ("README.md", "README.hy.md", "README.ru.md")] + [config.DOCS_DIR / lang / "database.md" for lang in config.LANGS]
    for path in guides:
        examples = re.findall(r"```sql\n(.*?)```", path.read_text(encoding="utf-8"), re.DOTALL)
        assert examples, path
        for sql in examples:
            assert database.execute(sql).fetchall(), f"{path}: no rows\n{sql}"
