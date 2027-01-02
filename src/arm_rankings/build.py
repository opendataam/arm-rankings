"""Step 3: build the database from the local sources only.

The database is assembled in a temporary file and replaces the previous one only when no check reports an error.
"""

import logging
from collections import Counter
from itertools import islice
from pathlib import Path

import duckdb

from . import config
from .parsers import PARSERS, LayoutError, Parsed
from .reference import reference, released_as
from .translations import translated, translation_map
from .utils import read_json, sha256_file

log = logging.getLogger(__name__)


def insert(connection, table: str, records, batch_size: int = 2000) -> None:
    """Insert dictionaries by column name; columns missing from a record become NULL, unknown keys are ignored."""
    columns = [row[0] for row in connection.execute(f"DESCRIBE {table}").fetchall()]
    iterator = iter(records)
    while batch := list(islice(iterator, batch_size)):
        row = "(" + ", ".join("?" for _ in columns) + ")"
        connection.execute(f"INSERT INTO {table} VALUES {', '.join(row for _ in batch)}",
                           [record.get(column) for record in batch for column in columns])


def trilingual(records: dict, text, prefix: str) -> dict:
    return {f"{prefix}_{lang}": translated(records, text, lang) for lang in ("hy", "en", "ru")}


def load_dimensions(connection, translations) -> None:
    insert(connection, "meta_language", [{"lang": "hy", "name_en": "Armenian", "name_native": "Հայերեն"},
                                         {"lang": "en", "name_en": "English", "name_native": "English"},
                                         {"lang": "ru", "name_en": "Russian", "name_native": "Русский"}])
    insert(connection, "dim_ranking", [{**row, **trilingual(translations, row["name_en"], "name"),
                                        **trilingual(translations, row["publisher_en"], "publisher"),
                                        **trilingual(translations, row["description_en"], "description")} for row in reference("rankings")])
    for table, name in (("dim_indicator", "indicators"), ("dim_country", "countries")):
        insert(connection, table, [{**row, **trilingual(translations, row["name_en"], "name")} for row in reference(name)])
    insert(connection, "country_alias", [{**row, "source_code": row["source_code"] or ""} for row in reference("aliases")])


def load_catalog(connection, translations, documents: list[dict], files: dict) -> None:
    insert(connection, "meta_document", [{**document, "ranking_code": document["ranking"], "title_source": document["title"],
                                          **trilingual(translations, document["title"], "title")} for document in documents])
    insert(connection, "meta_file", [files[file_id] for document in documents for file_id in document["file_ids"]])
    insert(connection, "meta_document_file", [
        {"document_id": document["document_id"], "file_id": file_id, "edition_no": number,
         "is_latest": number == len(document["file_ids"])}
        for document in documents for number, file_id in enumerate(document["file_ids"], 1)])


def match_countries(parsed: Parsed, ranking: str, countries: set, aliases: dict) -> tuple[list[dict], Counter]:
    """Observations with codes of dim_country, and what is left out. An unknown name and a repeated country are errors."""
    observations, skipped, seen = [], Counter(parsed.skipped), set()
    for value in parsed.values:
        name = (ranking, value["source_code"], value["source_name"])
        code = aliases[name] if name in aliases else value["source_code"]
        if name in aliases and code is None:
            skipped["averages of regions and groups"] += 1
            continue
        if code not in countries:
            raise LayoutError(f"{value['source_ref']}: unknown country {name}; add it to data/reference/countries.csv or aliases.csv")
        key = (value["indicator_code"], code, value["data_year"])
        if key in seen:
            raise LayoutError(f"{value['source_ref']}: {key} is in the file twice")
        seen.add(key)
        observations.append({**value, "country_code": code})
    return observations, skipped


def edition_year(ranking: str, series_kind: str, data_year: int) -> int | None:
    """The World Happiness Report and Freedom in the World describe the time before their year, the other editions have the year of their data."""
    return None if series_kind == "revised" else data_year + 1 if ranking in ("whr", "fiw") else data_year


def not_in_this_copy(documents: list[dict], files: dict) -> set:
    """Rankings whose files are not published with the code and have not been downloaded here (see reference.released_as)."""
    return {document["ranking"] for document in documents if document["ranking"] in released_as("local")
            and not (document["file_ids"] and all((config.ROOT / files[file_id]["local_path"]).exists() for file_id in document["file_ids"]))}


def load_file(connection, document: dict, file: dict, context: dict) -> int:
    path, ranking = config.ROOT / file["local_path"], document["ranking"]
    if sha256_file(path) != file["sha256"]:
        raise ValueError(f"{file['local_path']} differs from the checksum in the catalogue")
    try:
        parsed = PARSERS[ranking](path.read_bytes())
        observations, skipped = match_countries(parsed, ranking, context["countries"], context["aliases"])
    except LayoutError as error:
        raise LayoutError(f"{file['local_path']} ({ranking}): {error}") from error
    insert(connection, "meta_parse", [{"file_id": file["file_id"], "ranking_code": ranking, "n_source_values": parsed.n_source}])
    insert(connection, "skipped_value", [{"file_id": file["file_id"], "reason": reason, "n_values": count} for reason, count in skipped.items()])
    insert(connection, "observation", ({**record, "file_id": file["file_id"], "source_name": record["source_name"] or None,
                                        "edition_year": edition_year(*context["rankings"][record["indicator_code"]], record["data_year"])}
                                       for record in observations))
    return len(observations)


RANKS = """UPDATE observation SET rank_computed = ranked.place FROM (
    SELECT file_id, indicator_code, country_code, data_year,
           rank() OVER (PARTITION BY file_id, indicator_code, data_year ORDER BY if(lower_is_better, -score, score) DESC) AS place
    FROM observation JOIN dim_indicator USING (indicator_code)) ranked
    WHERE observation.file_id = ranked.file_id AND observation.indicator_code = ranked.indicator_code
      AND observation.country_code = ranked.country_code AND observation.data_year = ranked.data_year"""


def run_sql(connection, name: str) -> None:
    connection.execute((config.SQL_DIR / name).read_text(encoding="utf-8"))


def build(destination: Path | None = None, without: tuple = ()) -> None:
    """The whole database, or a copy without some rankings for the release (see snapshot.py)."""
    destination = destination or config.DUCKDB_PATH
    documents = [document for document in read_json(config.CATALOG_DIR / "documents.json", []) if document["ranking"] not in without]
    files = {record["file_id"]: record for record in read_json(config.CATALOG_DIR / "files.json", [])}
    if not (documents and files):
        raise RuntimeError("The catalogue is empty; run `make catalog` and `make fetch` first")
    absent = not_in_this_copy(documents, files)
    if absent:
        log.warning("Without %s: their files are not published with the code, get them with `make catalog fetch`", ", ".join(sorted(absent)))
        documents = [document for document in documents if document["ranking"] not in absent]
    temporary = destination.with_name(f"{destination.stem}.building.duckdb")
    temporary.unlink(missing_ok=True)
    translations = translation_map()
    kinds = {row["ranking_code"]: row["series_kind"] for row in reference("rankings")}
    context = {"countries": {row["country_code"] for row in reference("countries")},
               # a file may hold indicators of several rankings: indicator -> its ranking and the kind of its series
               "rankings": {row["indicator_code"]: (row["ranking_code"], kinds[row["ranking_code"]]) for row in reference("indicators")},
               "aliases": {(row["ranking_code"], row["source_code"] or "", row["source_name"]): row["country_code"] for row in reference("aliases")}}
    connection = duckdb.connect(str(temporary))
    try:
        run_sql(connection, "schema.sql")
        load_dimensions(connection, translations)
        load_catalog(connection, translations, documents, files)
        for document in documents:
            for file_id in document["file_ids"]:
                count = load_file(connection, document, files[file_id], context)
                log.info("%s: %d observations from %s", document["ranking"], count, files[file_id]["local_path"])
        connection.execute(RANKS)
        insert(connection, "translation", [
            {**record, "reviewed": record.get("reviewed") == "true"} for _, record in sorted(translations.items())])
        run_sql(connection, "views.sql")
        run_sql(connection, "qc.sql")
        errors = connection.execute("SELECT check_name, details FROM qc_summary WHERE status = 'ERROR' ORDER BY 1").fetchall()
        n_observations = connection.execute("SELECT count(*) FROM observation").fetchone()[0]
    except Exception:
        connection.close()
        temporary.unlink(missing_ok=True)
        raise
    connection.close()
    if errors:
        # The temporary file stays for the investigation; the previous database is untouched.
        raise RuntimeError(f"Quality checks failed, see {temporary}: " + "; ".join(f"{name}: {details}" for name, details in errors))
    temporary.replace(destination)
    log.info("Built %s: %d observations", destination, n_observations)


def open_database() -> duckdb.DuckDBPyConnection:
    if not config.DUCKDB_PATH.exists():
        raise FileNotFoundError(f"{config.DUCKDB_PATH} does not exist; run `make build` or `make download`")
    return duckdb.connect(str(config.DUCKDB_PATH), read_only=True)


def print_qc() -> None:
    connection = open_database()
    rows = connection.execute("""SELECT status, check_name, details FROM qc_summary
        ORDER BY CASE status WHEN 'ERROR' THEN 0 WHEN 'WARN' THEN 1 ELSE 2 END, check_name""").fetchall()
    connection.close()
    for status, name, details in rows:
        print(f"{status:5} {name:26} {details}")
