"""Generated documentation: inventories, the data dictionary and the figures in the README files."""

import logging
import re

from . import config
from .build import open_database
from .utils import write_text

log = logging.getLogger(__name__)
STATS = re.compile(r"(<!-- stats:start -->\n).*?(<!-- stats:end -->)", re.DOTALL)
TEXT = {
    "en": {
        "title": "Source inventory", "generated": "Generated from the database by `make docs`; do not edit.",
        "columns": ("document", "file", "format", "size, KiB", "observations", "released", "edition", "collected now"),
        "yes": "yes", "no": "no",
        "stats": ("Figure", "Value"), "collected": "Collected on", "files": "Source files", "rankings": "Rankings",
        "indicators": "Indicators", "countries": "Countries and territories", "observations": "Scores with places", "periods": "Years of the data", "checks": "Quality checks"},
    "hy": {
        "title": "Աղբյուրների ցանկ", "generated": "Ստեղծված է բազայից `make docs` հրամանով․ ձեռքով մի խմբագրեք։",
        "columns": ("փաստաթուղթ", "ֆայլ", "ձևաչափ", "չափ, ԿԲ", "դիտարկումներ", "հրապարակման օրը", "խմբագրություն", "հավաքվում է"),
        "yes": "այո", "no": "ոչ",
        "stats": ("Ցուցանիշ", "Արժեք"), "collected": "Հավաքման ամսաթիվ", "files": "Սկզբնական ֆայլեր", "rankings": "Վարկանիշներ",
        "indicators": "Ցուցանիշներ", "countries": "Երկրներ և տարածքներ", "observations": "Միավորներ և տեղեր", "periods": "Տվյալների տարիները", "checks": "Որակի ստուգումներ"},
    "ru": {
        "title": "Перечень источников", "generated": "Создано из базы командой `make docs`; не редактировать вручную.",
        "columns": ("документ", "файл", "формат", "размер, КиБ", "наблюдений", "дата выхода", "редакция", "собирается"),
        "yes": "да", "no": "нет",
        "stats": ("Показатель", "Значение"), "collected": "Дата сбора", "files": "Исходных файлов", "rankings": "Рейтингов",
        "indicators": "Показателей", "countries": "Стран и территорий", "observations": "Баллов с местами", "periods": "Годы данных", "checks": "Проверки качества"},
}
SECTIONS = (("meta_", "Metadata and provenance"), ("skipped_", "Metadata and provenance"), ("dim_", "Dimensions"), ("country_", "Dimensions"),
            ("observation", "Observations"), ("translation", "Translations"), ("qc_", "Data quality"), ("v_", "Views"))


def markdown_row(values) -> str:
    return "| " + " | ".join("" if value is None else str(value).replace("|", "\\|").replace("\n", " ") for value in values) + " |"


def markdown_table(header, rows) -> str:
    return "\n".join([markdown_row(header), "|" + "---|" * len(header), *(markdown_row(row) for row in rows)])


def counts(connection) -> dict:
    """Figures quoted in the README files and in the release notes: of the rankings this project publishes, the same in every copy."""
    row = connection.execute("""
        SELECT (SELECT max(last_seen_at)::DATE FROM meta_document), (SELECT count(*) FROM v_sources JOIN dim_ranking USING (ranking_code) WHERE release <> 'local'),
               count(DISTINCT ranking_code),
               count(DISTINCT indicator_code), count(DISTINCT country_code), count(*), min(data_year), max(data_year),
               count(*) FILTER (WHERE release = 'separate') FROM v_observation WHERE release <> 'local'""").fetchone()
    result = dict(zip(("collected", "files", "rankings", "indicators", "countries", "observations", "first", "last", "share_alike"), row))
    result["checks"] = dict(connection.execute("SELECT status, count(*) FROM qc_summary GROUP BY status ORDER BY status").fetchall())
    return result


def write_inventory(connection) -> None:
    for lang in config.LANGS:
        text = TEXT[lang]
        rows = connection.execute(f"""
            SELECT '[' || coalesce(title_{lang}, title_source, original_filename) || '](' || replace(url, ' ', '%20') || ')', file_id, ext,
                   round(size_bytes / 1024.0)::BIGINT, n_observations, released, edition_no, if(is_listed, ?, ?)
            FROM v_sources JOIN dim_ranking USING (ranking_code) ORDER BY position, released, edition_no""", [text["yes"], text["no"]]).fetchall()
        write_text(config.DOCS_DIR / lang / "inventory.md",
                   f"# {text['title']}\n\n{text['generated']}\n\n{markdown_table(text['columns'], rows)}\n")


def write_dictionary(connection) -> None:
    objects = connection.execute("""
        SELECT table_name, 'table', comment FROM duckdb_tables() WHERE schema_name = 'main'
        UNION ALL SELECT view_name, 'view', comment FROM duckdb_views() WHERE schema_name = 'main' AND NOT internal
        ORDER BY 1""").fetchall()
    columns = {}
    for table, *column in connection.execute("""SELECT table_name, column_name, data_type, comment FROM duckdb_columns()
            WHERE schema_name = 'main' ORDER BY table_name, column_index""").fetchall():
        columns.setdefault(table, []).append(column)
    lines, written = ["# Data dictionary", "", TEXT["en"]["generated"]], set()
    for section in dict.fromkeys(title for _, title in SECTIONS):
        prefixes = tuple(prefix for prefix, title in SECTIONS if title == section)
        selected = [record for record in objects if record[0].startswith(prefixes)]
        lines += ["", f"## {section}"] if selected else []
        for name, kind, comment in selected:
            written.add(name)
            n_rows = connection.execute(f'SELECT count(*) FROM "{name}"').fetchone()[0]
            lines += ["", f"### `{name}`", "", f"{kind.capitalize()}, {n_rows:,} rows. {comment or ''}".rstrip(), "",
                      markdown_table(("column", "type", "description"), [(f"`{column}`", *rest) for column, *rest in columns[name]])]
    missing = {record[0] for record in objects} - written
    if missing:
        raise ValueError(f"Add the prefixes of {sorted(missing)} to docs.SECTIONS")
    write_text(config.DOCS_DIR / "data_dictionary.md", "\n".join(lines) + "\n")


def write_readme_figures(connection) -> None:
    figures = counts(connection)
    for lang, name in (("en", "README.md"), ("hy", "README.hy.md"), ("ru", "README.ru.md")):
        text, path = TEXT[lang], config.DOCS_DIR.parent / name
        number = (lambda value: f"{value:,}") if lang == "en" else (lambda value: f"{value:,}".replace(",", "\u00a0"))
        table = markdown_table(text["stats"], [
            (text["collected"], figures["collected"]), (text["files"], number(figures["files"])),
            (text["rankings"], figures["rankings"]), (text["indicators"], figures["indicators"]), (text["countries"], figures["countries"]),
            (text["observations"], number(figures["observations"])), (text["periods"], f"{figures['first']}–{figures['last']}"),
            (text["checks"], ", ".join(f"{count} {status}" for status, count in figures["checks"].items()))])
        parts = STATS.split(path.read_text(encoding="utf-8"))
        if len(parts) != 4:
            raise ValueError(f"{name} must contain one <!-- stats:start --> … <!-- stats:end --> block")
        before, start, end, after = parts
        write_text(path, f"{before}{start}{table}\n{end}{after}")


def generate() -> None:
    connection = open_database()
    try:
        write_inventory(connection)
        write_dictionary(connection)
        write_readme_figures(connection)
    finally:
        connection.close()
    log.info("Generated the inventories, the data dictionary and the README figures")
