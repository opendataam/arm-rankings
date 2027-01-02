-- Tables. Every table and every column has a comment: docs/data_dictionary.md is generated from them.
-- No semicolons inside SQL comments or COMMENT texts of this file: it is executed as one script.

CREATE TABLE meta_language (
    lang VARCHAR PRIMARY KEY,
    name_en VARCHAR NOT NULL,
    name_native VARCHAR NOT NULL
);
COMMENT ON TABLE meta_language IS 'Languages of the database.';
COMMENT ON COLUMN meta_language.lang IS 'ISO 639-1 code: hy, en or ru.';
COMMENT ON COLUMN meta_language.name_en IS 'English name of the language.';
COMMENT ON COLUMN meta_language.name_native IS 'Name of the language in the language itself.';

CREATE TABLE meta_document (
    document_id VARCHAR PRIMARY KEY,
    ranking_code VARCHAR NOT NULL,
    url VARCHAR NOT NULL,
    page_url VARCHAR NOT NULL,
    original_filename VARCHAR NOT NULL,
    released DATE,
    title_source VARCHAR NOT NULL,
    title_hy VARCHAR,
    title_en VARCHAR,
    title_ru VARCHAR,
    is_listed BOOLEAN NOT NULL,
    first_seen_at TIMESTAMPTZ NOT NULL,
    last_seen_at TIMESTAMPTZ NOT NULL
);
COMMENT ON TABLE meta_document IS 'Documents: one table or one set of requests to an interface for a ranking and a release. The files of the Human Development Index and of GDP per capita hold other rankings as well.';
COMMENT ON COLUMN meta_document.document_id IS 'Stable identifier derived from the address.';
COMMENT ON COLUMN meta_document.ranking_code IS 'Ranking, the main one when the file holds several.';
COMMENT ON COLUMN meta_document.url IS 'Address of the file, for an API the first of several requests.';
COMMENT ON COLUMN meta_document.page_url IS 'Page of the publisher about the data.';
COMMENT ON COLUMN meta_document.original_filename IS 'File name in the address, a name of this project for an API.';
COMMENT ON COLUMN meta_document.released IS 'Day of the release, NULL when it is not established.';
COMMENT ON COLUMN meta_document.title_source IS 'Title given by this project after the name of the publication.';
COMMENT ON COLUMN meta_document.title_hy IS 'Title in Armenian.';
COMMENT ON COLUMN meta_document.title_en IS 'Title in English.';
COMMENT ON COLUMN meta_document.title_ru IS 'Title in Russian.';
COMMENT ON COLUMN meta_document.is_listed IS 'FALSE when the document is no longer collected and only the archived copy remains.';
COMMENT ON COLUMN meta_document.first_seen_at IS 'First collection of the document.';
COMMENT ON COLUMN meta_document.last_seen_at IS 'Last collection of the document.';

CREATE TABLE meta_file (
    file_id VARCHAR PRIMARY KEY,
    sha256 VARCHAR NOT NULL UNIQUE,
    ext VARCHAR NOT NULL,
    size_bytes BIGINT NOT NULL,
    downloaded_at TIMESTAMPTZ NOT NULL,
    local_path VARCHAR NOT NULL
);
COMMENT ON TABLE meta_file IS 'Distinct downloaded files. One row is one content.';
COMMENT ON COLUMN meta_file.file_id IS 'First 16 characters of the SHA-256.';
COMMENT ON COLUMN meta_file.sha256 IS 'SHA-256 of the file, checked before every build.';
COMMENT ON COLUMN meta_file.ext IS 'File format.';
COMMENT ON COLUMN meta_file.size_bytes IS 'Size in bytes.';
COMMENT ON COLUMN meta_file.downloaded_at IS 'Time of the first download of this content.';
COMMENT ON COLUMN meta_file.local_path IS 'Archived copy, relative to the repository root.';

CREATE TABLE meta_document_file (
    document_id VARCHAR NOT NULL,
    file_id VARCHAR NOT NULL,
    edition_no INTEGER NOT NULL,
    is_latest BOOLEAN NOT NULL,
    PRIMARY KEY (document_id, file_id)
);
COMMENT ON TABLE meta_document_file IS 'Editions: the files found under the address of a document over time.';
COMMENT ON COLUMN meta_document_file.document_id IS 'Document.';
COMMENT ON COLUMN meta_document_file.file_id IS 'File.';
COMMENT ON COLUMN meta_document_file.edition_no IS 'Number of the edition, 1 for the first collected one.';
COMMENT ON COLUMN meta_document_file.is_latest IS 'TRUE for the edition currently published.';

CREATE TABLE meta_parse (
    file_id VARCHAR PRIMARY KEY,
    ranking_code VARCHAR NOT NULL,
    n_source_values INTEGER NOT NULL
);
COMMENT ON TABLE meta_parse IS 'How many values of the loaded indicators each file has, before anything is left out.';
COMMENT ON COLUMN meta_parse.file_id IS 'File.';
COMMENT ON COLUMN meta_parse.ranking_code IS 'Ranking and name of the parser.';
COMMENT ON COLUMN meta_parse.n_source_values IS 'Number of values. Each of them is an observation or is counted in skipped_value.';

CREATE TABLE skipped_value (
    file_id VARCHAR NOT NULL,
    reason VARCHAR NOT NULL,
    n_values INTEGER NOT NULL,
    PRIMARY KEY (file_id, reason)
);
COMMENT ON TABLE skipped_value IS 'Values deliberately not loaded.';
COMMENT ON COLUMN skipped_value.file_id IS 'File.';
COMMENT ON COLUMN skipped_value.reason IS 'Why the values are left out, for example averages of regions.';
COMMENT ON COLUMN skipped_value.n_values IS 'Number of values.';

CREATE TABLE dim_ranking (
    ranking_code VARCHAR PRIMARY KEY,
    position INTEGER NOT NULL,
    name_hy VARCHAR,
    name_en VARCHAR NOT NULL,
    name_ru VARCHAR,
    publisher_hy VARCHAR,
    publisher_en VARCHAR NOT NULL,
    publisher_ru VARCHAR,
    basis VARCHAR NOT NULL,
    series_kind VARCHAR NOT NULL,
    licence VARCHAR NOT NULL,
    licence_url VARCHAR NOT NULL,
    release VARCHAR NOT NULL,
    computes_place BOOLEAN NOT NULL,
    method_url VARCHAR NOT NULL,
    description_hy VARCHAR,
    description_en VARCHAR NOT NULL,
    description_ru VARCHAR
);
COMMENT ON TABLE dim_ranking IS 'International rankings and indexes, and indicators by which countries are ranked. dim_indicator.lower_is_better says which end of the list is the first place.';
COMMENT ON COLUMN dim_ranking.ranking_code IS 'Code given by this project.';
COMMENT ON COLUMN dim_ranking.position IS 'Order for display.';
COMMENT ON COLUMN dim_ranking.name_hy IS 'Name in Armenian.';
COMMENT ON COLUMN dim_ranking.name_en IS 'Name in English.';
COMMENT ON COLUMN dim_ranking.name_ru IS 'Name in Russian.';
COMMENT ON COLUMN dim_ranking.publisher_hy IS 'Publisher in Armenian.';
COMMENT ON COLUMN dim_ranking.publisher_en IS 'Publisher in English.';
COMMENT ON COLUMN dim_ranking.publisher_ru IS 'Publisher in Russian.';
COMMENT ON COLUMN dim_ranking.basis IS 'What the index is made of: statistics, survey, experts or mixed.';
COMMENT ON COLUMN dim_ranking.series_kind IS 'editions: each year is as printed in the edition of that year. revised: the publisher recalculates all years in every release, so old reports show other values.';
COMMENT ON COLUMN dim_ranking.licence IS 'Licence of the publisher for the data.';
COMMENT ON COLUMN dim_ranking.licence_url IS 'Page with the licence.';
COMMENT ON COLUMN dim_ranking.release IS 'What this project publishes: open is in the released database, separate is a file of its own, local is only in a database built from files downloaded by the user, because the terms allow non-commercial use only.';
COMMENT ON COLUMN dim_ranking.computes_place IS 'Whether a place missing in the source may be computed here. False when the publisher gives no places on purpose or its terms do not allow changes.';
COMMENT ON COLUMN dim_ranking.method_url IS 'Page about the index and its method.';
COMMENT ON COLUMN dim_ranking.description_hy IS 'What it measures and how to compare the years, in Armenian.';
COMMENT ON COLUMN dim_ranking.description_en IS 'What it measures and how to compare the years, in English.';
COMMENT ON COLUMN dim_ranking.description_ru IS 'What it measures and how to compare the years, in Russian.';

CREATE TABLE dim_indicator (
    indicator_code VARCHAR PRIMARY KEY,
    ranking_code VARCHAR NOT NULL,
    position INTEGER NOT NULL,
    name_hy VARCHAR,
    name_en VARCHAR NOT NULL,
    name_ru VARCHAR,
    scale_min DOUBLE,
    scale_max DOUBLE,
    margin_level INTEGER,
    break_year INTEGER,
    unit VARCHAR,
    lower_is_better BOOLEAN NOT NULL
);
COMMENT ON TABLE dim_indicator IS 'Indicators: most rankings have one, governance has six, innovation three, GDP per capita two, B-READY ten.';
COMMENT ON COLUMN dim_indicator.indicator_code IS 'Code given by this project.';
COMMENT ON COLUMN dim_indicator.ranking_code IS 'Ranking.';
COMMENT ON COLUMN dim_indicator.position IS 'Order for display.';
COMMENT ON COLUMN dim_indicator.name_hy IS 'Name in Armenian.';
COMMENT ON COLUMN dim_indicator.name_en IS 'Name in English.';
COMMENT ON COLUMN dim_indicator.name_ru IS 'Name in Russian.';
COMMENT ON COLUMN dim_indicator.scale_min IS 'Lowest possible score. Freedom in the World takes away up to four points for a forced change of the ethnic composition, so it goes below zero. NULL for growth, which has no lower limit.';
COMMENT ON COLUMN dim_indicator.scale_max IS 'Highest possible score, NULL for an amount without an upper limit.';
COMMENT ON COLUMN dim_indicator.margin_level IS 'Confidence level of the bounds of the score in percent, NULL when there are no bounds or the source does not state the level.';
COMMENT ON COLUMN dim_indicator.break_year IS 'First year of the present method when the publisher warns that earlier years are not comparable, otherwise NULL.';
COMMENT ON COLUMN dim_indicator.unit IS 'Unit of an indicator that is not a score: usd (US dollars at the exchange rate of the year), intl_usd (international dollars, at purchasing power parity), years, percent or ug_m3 (micrograms per cubic metre). NULL for a score.';
COMMENT ON COLUMN dim_indicator.lower_is_better IS 'TRUE when the lowest value has the first place: inequality, risk, pollution, payments for health.';

CREATE TABLE dim_country (
    country_code VARCHAR PRIMARY KEY,
    iso2 VARCHAR,
    m49 VARCHAR,
    name_hy VARCHAR,
    name_en VARCHAR NOT NULL,
    name_ru VARCHAR,
    is_comparison BOOLEAN NOT NULL,
    note VARCHAR
);
COMMENT ON TABLE dim_country IS 'Countries and territories that appear in the rankings. A name is not a statement on the status of a territory.';
COMMENT ON COLUMN dim_country.country_code IS 'ISO 3166-1 alpha-3, XKX for Kosovo, codes X_ of this project for territories without a code.';
COMMENT ON COLUMN dim_country.iso2 IS 'ISO 3166-1 alpha-2.';
COMMENT ON COLUMN dim_country.m49 IS 'Numeric code of the UN.';
COMMENT ON COLUMN dim_country.name_hy IS 'Name in Armenian.';
COMMENT ON COLUMN dim_country.name_en IS 'Name in English.';
COMMENT ON COLUMN dim_country.name_ru IS 'Name in Russian.';
COMMENT ON COLUMN dim_country.is_comparison IS 'TRUE for Armenia and the seven countries it is compared with: Georgia, Azerbaijan, Türkiye, Iran, Russia, Moldova and Estonia.';
COMMENT ON COLUMN dim_country.note IS 'Remark on the code.';

CREATE TABLE country_alias (
    ranking_code VARCHAR NOT NULL,
    source_code VARCHAR NOT NULL,
    source_name VARCHAR NOT NULL,
    country_code VARCHAR,
    note VARCHAR,
    PRIMARY KEY (ranking_code, source_code, source_name)
);
COMMENT ON TABLE country_alias IS 'Names and codes of the sources that are not codes of dim_country. A name that is neither here nor there stops the build.';
COMMENT ON COLUMN country_alias.ranking_code IS 'Ranking.';
COMMENT ON COLUMN country_alias.source_code IS 'Code in the source, empty when it has none.';
COMMENT ON COLUMN country_alias.source_name IS 'Name in the source.';
COMMENT ON COLUMN country_alias.country_code IS 'Country, NULL for averages of regions and groups, which are not loaded.';
COMMENT ON COLUMN country_alias.note IS 'Remark.';

CREATE TABLE observation (
    file_id VARCHAR NOT NULL,
    indicator_code VARCHAR NOT NULL,
    country_code VARCHAR NOT NULL,
    data_year INTEGER NOT NULL,
    edition_year INTEGER,
    score DOUBLE NOT NULL,
    score_lower DOUBLE,
    score_upper DOUBLE,
    rank_published INTEGER,
    rank_lower INTEGER,
    rank_upper INTEGER,
    rank_computed INTEGER,
    category VARCHAR,
    source_name VARCHAR,
    source_ref VARCHAR NOT NULL,
    PRIMARY KEY (file_id, indicator_code, country_code, data_year)
);
COMMENT ON TABLE observation IS 'Scores and places of all countries. One row is one country in one year of one indicator in one file.';
COMMENT ON COLUMN observation.file_id IS 'File.';
COMMENT ON COLUMN observation.indicator_code IS 'Indicator.';
COMMENT ON COLUMN observation.country_code IS 'Country or territory.';
COMMENT ON COLUMN observation.data_year IS 'Year of the data in the source. The report may come out a year later.';
COMMENT ON COLUMN observation.edition_year IS 'Year of the edition that printed the value, NULL when the publisher recalculates the whole series.';
COMMENT ON COLUMN observation.score IS 'Score as published, not rounded.';
COMMENT ON COLUMN observation.score_lower IS 'Lower bound of the score as published.';
COMMENT ON COLUMN observation.score_upper IS 'Upper bound of the score as published.';
COMMENT ON COLUMN observation.rank_published IS 'Place given by the publisher.';
COMMENT ON COLUMN observation.rank_lower IS 'Best place within the margin of error as published.';
COMMENT ON COLUMN observation.rank_upper IS 'Worst place within the margin of error as published.';
COMMENT ON COLUMN observation.rank_computed IS 'Place computed by this project from the published scores of all countries and territories in the file, for checks also where computes_place is false. Equal scores share the best place. The place to show is v_observation.rank.';
COMMENT ON COLUMN observation.category IS 'Group given by the publisher. Freedom in the World: F free, PF partly free, NF not free. NULL for the other rankings.';
COMMENT ON COLUMN observation.source_name IS 'Name of the country in the source.';
COMMENT ON COLUMN observation.source_ref IS 'Cell, line or record of the file with the score.';

CREATE TABLE translation (
    source_text VARCHAR PRIMARY KEY,
    source_lang VARCHAR NOT NULL,
    hy VARCHAR,
    en VARCHAR,
    ru VARCHAR,
    method VARCHAR,
    reviewed BOOLEAN NOT NULL
);
COMMENT ON TABLE translation IS 'Translation memory used by the dimensions and titles.';
COMMENT ON COLUMN translation.source_text IS 'Text as published.';
COMMENT ON COLUMN translation.source_lang IS 'Language of the published text.';
COMMENT ON COLUMN translation.hy IS 'Armenian text.';
COMMENT ON COLUMN translation.en IS 'English text.';
COMMENT ON COLUMN translation.ru IS 'Russian text.';
COMMENT ON COLUMN translation.method IS 'Where the translation comes from: official, a model name, assistant or manual.';
COMMENT ON COLUMN translation.reviewed IS 'TRUE only when a person has checked the translation.';

CREATE TABLE qc_summary (
    check_name VARCHAR PRIMARY KEY,
    status VARCHAR NOT NULL,
    details VARCHAR NOT NULL
);
COMMENT ON TABLE qc_summary IS 'Results of the quality checks of the build.';
COMMENT ON COLUMN qc_summary.check_name IS 'Name of the check.';
COMMENT ON COLUMN qc_summary.status IS 'OK, WARN (a property of the source) or ERROR (stops the build).';
COMMENT ON COLUMN qc_summary.details IS 'Number of cases and an explanation.';
