import zipfile

import pytest
import requests
from conftest import API_URL, GII, GII_URL, VDEM, VDEM_URL, api_answer

from arm_rankings import build, catalog, config, docs, fetch, release, snapshot, translations
from arm_rankings.parsers import LayoutError
from arm_rankings.utils import read_json


class Asset:
    """Answer of GitHub for a release file."""

    def __init__(self, content):
        self.content, self.text = content, content.decode("utf-8", errors="replace")

    def raise_for_status(self):
        pass

    def iter_content(self, size):
        yield self.content


def collect(site):
    catalog.crawl()
    fetch.download_all(site)


def rows(sql):
    connection = build.open_database()
    try:
        return connection.execute(sql).fetchall()
    finally:
        connection.close()


def test_from_the_sites_to_the_release(project, site, monkeypatch):
    collect(site)
    build.build()
    assert rows("SELECT indicator_code, data_year, edition_year, score, rank, n_countries, rank_source FROM v_armenia ORDER BY 1, 2") == [
        ("gii", 2025, 2025, 30.5, 2, 2, "publisher"), ("gii", 2026, 2026, 32.25, 1, 2, "publisher"), ("gii_inputs", 2026, 2026, 40.0, 1, 1, "publisher"),
        ("gii_outputs", 2026, 2026, 25.0, 1, 1, "publisher"), ("spi", 2024, None, 82.18, 1, 1, "computed"),
        ("vdem_libdem", 2025, None, 0.371, 2, 2, "computed"), ("whr", 2024, 2025, 5.494, 1, 1, "publisher"), ("whr", 2025, 2026, 5.584, 2, 2, "publisher")]
    assert rows("SELECT country_code, country_ru FROM v_observation WHERE indicator_code = 'vdem_libdem' ORDER BY rank") == [
        ("XKX", "Косово"), ("ARM", "Армения")]
    assert rows("SELECT reason, sum(n_values)::INTEGER FROM skipped_value GROUP BY 1 ORDER BY 1") == [
        ("averages of regions and groups", 2), ("years before 1991", 1)]
    assert rows("SELECT check_name FROM qc_summary WHERE status = 'ERROR'") == []

    docs.generate()
    for name in ("README.md", "docs/hy/inventory.md", "docs/data_dictionary.md"):
        assert len((project / name).read_text(encoding="utf-8")) > 200, name

    manifest = snapshot.create_snapshot()
    monkeypatch.setattr(release, "git", lambda *arguments: "" if arguments[0] == "status" else "0" * 40)
    staged = {path.name for path in release.release().iterdir()}
    assert staged == {*release.CONTENTS, "SHA256SUMS", "RELEASE_NOTES.md"}

    with pytest.raises(FileExistsError):
        snapshot.decompress_database()
    snapshot.clean()
    snapshot.decompress_database()
    assert build.sha256_file(config.DUCKDB_PATH) == manifest["database"]["sha256"]
    assert rows("SELECT count(*) FROM v_observation WHERE ranking_code = 'vdem'") == [(0,)]
    assert rows(f"SELECT count(*), min(licence) FROM read_parquet('{config.SHARE_ALIKE_PATH.as_posix()}')") == [(2, "CC BY-SA 4.0")]

    snapshot.clean()
    release.download(get=lambda url, **kwargs: Asset((config.RELEASE_DIR / url.rsplit("/", 1)[1]).read_bytes()))
    assert build.sha256_file(config.DUCKDB_PATH) == manifest["database"]["sha256"]


def test_a_ranking_with_non_commercial_terms_stays_on_this_computer(project, site, monkeypatch):
    url = "https://example.test/2026.csv"
    site.files[url] = b"ISO;Score 2026;Rank;Country_EN;Year (N)\nARM;67,02;;Armenia;2026\nGEO;40,77;2;Georgia;2026\n"
    monkeypatch.setattr(config, "DOCUMENTS", (*config.DOCUMENTS, {**config.DOCUMENTS[0], "ranking": "rsf", "url": url}))
    collect(site)
    assert [path.suffix for path in config.LOCAL_DIR.iterdir()] == [".csv"] and len(list(config.FILES_DIR.iterdir())) == 4
    build.build()
    # the publisher gives no place, and the terms do not let us compute one
    assert rows("SELECT country_code, rank, rank_source, rank_computed FROM v_observation WHERE indicator_code = 'rsf' ORDER BY 1") == [
        ("ARM", None, None, 1), ("GEO", 2, "publisher", 2)]
    connection = build.open_database()
    assert docs.counts(connection)["rankings"] == 4
    connection.close()

    snapshot.create_snapshot()
    monkeypatch.setattr(release, "git", lambda *arguments: "" if arguments[0] == "status" else "0" * 40)
    with zipfile.ZipFile(release.release() / release.RAW_ZIP) as archive:
        assert [name for name in archive.namelist() if "/local/" in name] == []
    snapshot.clean()
    snapshot.decompress_database()
    assert rows("SELECT count(*) FROM v_observation WHERE ranking_code = 'rsf'") == [(0,)]
    snapshot.clean()

    # a clone of the repository has the catalogue but not the file
    for path in config.LOCAL_DIR.iterdir():
        path.unlink()
    build.build()
    assert rows("SELECT count(*) FROM meta_document WHERE ranking_code = 'rsf'") == [(0,)]
    assert rows("SELECT count(*) FROM v_observation WHERE ranking_code = 'vdem'") == [(2,)]


def test_unchanged_files_are_not_downloaded_again(project, site):
    collect(site)
    before = read_json(config.CATALOG_DIR / "files.json")
    collect(site)
    assert read_json(config.CATALOG_DIR / "files.json") == before


def test_replaced_file_becomes_a_new_edition(project, site):
    collect(site)
    site.files[VDEM_URL] = VDEM.replace(b"0.371", b"0.471")
    collect(site)
    build.build()
    assert rows("SELECT edition_no, is_latest, n_observations FROM v_sources WHERE ranking_code = 'vdem' ORDER BY 1") == [(1, False, 2), (2, True, 2)]
    assert rows("SELECT score, rank, n_countries FROM v_armenia WHERE indicator_code = 'vdem_libdem'") == [(0.471, 1, 2)]
    assert rows("SELECT status FROM qc_summary WHERE check_name = 'revised_values'") == [("WARN",)]


def test_a_new_release_replaces_whole_years(project, site, monkeypatch):
    """The new file has Georgia no longer: its place of the old release must not stand next to the places of the new one."""
    collect(site)
    new = "https://example.test/gii-2027.csv"
    site.files[new] = GII.replace(b'2026,"Index","GEO",2,2,1,31\n', b'2027,"Index","GEO",1,2,1,33\n')
    monkeypatch.setattr(config, "DOCUMENTS", (*config.DOCUMENTS, {**config.DOCUMENTS[0], "url": new, "released": "2027-09-28"}))
    collect(site)
    build.build()
    assert rows("SELECT data_year, country_code FROM v_observation_latest WHERE indicator_code = 'gii' ORDER BY 1, 2") == [
        (2025, "ARM"), (2025, "GEO"), (2026, "ARM"), (2027, "GEO")]


def test_removed_document_stays_in_the_database(project, site, monkeypatch):
    collect(site)
    monkeypatch.setattr(config, "DOCUMENTS", config.DOCUMENTS[1:])
    collect(site)
    build.build()
    assert rows("SELECT count(*) FROM v_observation_latest WHERE indicator_code = 'gii'") == [(4,)]
    assert rows("SELECT status FROM qc_summary WHERE check_name = 'documents_removed'") == [("WARN",)]


def test_one_failed_site_does_not_stop_the_others(project, site):
    site.files[GII_URL] = b"<!DOCTYPE html><html>404</html>"
    catalog.crawl()
    with pytest.raises(RuntimeError, match="1 documents were not downloaded: gii.csv.*HTML page"):
        fetch.download_all(site)
    assert len(read_json(config.CATALOG_DIR / "files.json")) == 3


def test_unknown_country_stops_the_build_and_keeps_the_database(project, site):
    collect(site)
    build.build()
    before = config.DUCKDB_PATH.read_bytes()
    site.files[API_URL] = api_answer([("ARM", "Armenia", 2024, 82.18), ("XYZ", "Atlantis", 2024, 90)])
    collect(site)
    with pytest.raises(LayoutError, match="Atlantis"):
        build.build()
    assert config.DUCKDB_PATH.read_bytes() == before


def test_repeated_country_stops_the_build(project, site):
    site.files[VDEM_URL] = VDEM + b"Armenia,ARM,2025,0.5,Asia\n"
    collect(site)
    with pytest.raises(LayoutError, match="twice"):
        build.build()


@pytest.mark.parametrize("old, new, check", [
    (b"32.25", b"132.25", "scale"), (b'"ARM",1,2,1,32.25', b'"ARM",3,3,1,32.25', "place_within_list"), (b'"ARM",1,2,1,32.25', b'"ARM",2,2,1,32.25', "armenia_place"),
    (b'"ARM",1,2,1,32.25', b'"ARM",1,1,2,32.25', "bounds")])
def test_a_wrong_value_stops_the_build(project, site, old, new, check):
    assert old in GII
    site.files[GII_URL] = GII.replace(old, new)
    collect(site)
    with pytest.raises(RuntimeError, match=f"{check}: "):
        build.build()
    assert not config.DUCKDB_PATH.exists()


def test_interrupted_translation_keeps_the_finished_part(project, site, monkeypatch):
    collect(site)
    labels = translations.read_csv("labels.csv")
    labels["Armenia"].update(hy="", ru="")
    translations.write_labels(labels)
    build.build()
    assert rows("SELECT status FROM qc_summary WHERE check_name = 'translation_coverage'") == [("WARN",)]
    monkeypatch.setattr(config, "LM_STUDIO_WORKERS", 1)
    answers = iter(["Հայաստան"])

    def ask(text, source, target):
        try:
            return next(answers)
        except StopIteration:
            raise requests.ConnectionError from None

    with pytest.raises(RuntimeError, match="LM Studio does not answer"):
        translations.translate(ask=ask)
    record = translations.read_csv("labels.csv")["Armenia"]
    assert (record["hy"], record["ru"], record["reviewed"]) == ("Հայաստան", "", "false")
