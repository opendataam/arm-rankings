# Data dictionary

Generated from the database by `make docs`; do not edit.

## Metadata and provenance

### `meta_document`

Table, 33 rows. Documents: one table or one set of requests to an interface for a ranking and a release. The files of the Human Development Index and of GDP per capita hold other rankings as well.

| column | type | description |
|---|---|---|
| `document_id` | VARCHAR | Stable identifier derived from the address. |
| `ranking_code` | VARCHAR | Ranking, the main one when the file holds several. |
| `url` | VARCHAR | Address of the file, for an API the first of several requests. |
| `page_url` | VARCHAR | Page of the publisher about the data. |
| `original_filename` | VARCHAR | File name in the address, a name of this project for an API. |
| `released` | DATE | Day of the release, NULL when it is not established. |
| `title_source` | VARCHAR | Title given by this project after the name of the publication. |
| `title_hy` | VARCHAR | Title in Armenian. |
| `title_en` | VARCHAR | Title in English. |
| `title_ru` | VARCHAR | Title in Russian. |
| `is_listed` | BOOLEAN | FALSE when the document is no longer collected and only the archived copy remains. |
| `first_seen_at` | TIMESTAMP WITH TIME ZONE | First collection of the document. |
| `last_seen_at` | TIMESTAMP WITH TIME ZONE | Last collection of the document. |

### `meta_document_file`

Table, 33 rows. Editions: the files found under the address of a document over time.

| column | type | description |
|---|---|---|
| `document_id` | VARCHAR | Document. |
| `file_id` | VARCHAR | File. |
| `edition_no` | INTEGER | Number of the edition, 1 for the first collected one. |
| `is_latest` | BOOLEAN | TRUE for the edition currently published. |

### `meta_file`

Table, 33 rows. Distinct downloaded files. One row is one content.

| column | type | description |
|---|---|---|
| `file_id` | VARCHAR | First 16 characters of the SHA-256. |
| `sha256` | VARCHAR | SHA-256 of the file, checked before every build. |
| `ext` | VARCHAR | File format. |
| `size_bytes` | BIGINT | Size in bytes. |
| `downloaded_at` | TIMESTAMP WITH TIME ZONE | Time of the first download of this content. |
| `local_path` | VARCHAR | Archived copy, relative to the repository root. |

### `meta_language`

Table, 3 rows. Languages of the database.

| column | type | description |
|---|---|---|
| `lang` | VARCHAR | ISO 639-1 code: hy, en or ru. |
| `name_en` | VARCHAR | English name of the language. |
| `name_native` | VARCHAR | Name of the language in the language itself. |

### `meta_parse`

Table, 33 rows. How many values of the loaded indicators each file has, before anything is left out.

| column | type | description |
|---|---|---|
| `file_id` | VARCHAR | File. |
| `ranking_code` | VARCHAR | Ranking and name of the parser. |
| `n_source_values` | INTEGER | Number of values. Each of them is an observation or is counted in skipped_value. |

### `skipped_value`

Table, 7 rows. Values deliberately not loaded.

| column | type | description |
|---|---|---|
| `file_id` | VARCHAR | File. |
| `reason` | VARCHAR | Why the values are left out, for example averages of regions. |
| `n_values` | INTEGER | Number of values. |

## Dimensions

### `country_alias`

Table, 285 rows. Names and codes of the sources that are not codes of dim_country. A name that is neither here nor there stops the build.

| column | type | description |
|---|---|---|
| `ranking_code` | VARCHAR | Ranking. |
| `source_code` | VARCHAR | Code in the source, empty when it has none. |
| `source_name` | VARCHAR | Name in the source. |
| `country_code` | VARCHAR | Country, NULL for averages of regions and groups, which are not loaded. |
| `note` | VARCHAR | Remark. |

### `dim_country`

Table, 230 rows. Countries and territories that appear in the rankings. A name is not a statement on the status of a territory.

| column | type | description |
|---|---|---|
| `country_code` | VARCHAR | ISO 3166-1 alpha-3, XKX for Kosovo, codes X_ of this project for territories without a code. |
| `iso2` | VARCHAR | ISO 3166-1 alpha-2. |
| `m49` | VARCHAR | Numeric code of the UN. |
| `name_hy` | VARCHAR | Name in Armenian. |
| `name_en` | VARCHAR | Name in English. |
| `name_ru` | VARCHAR | Name in Russian. |
| `is_comparison` | BOOLEAN | TRUE for Armenia and the seven countries it is compared with: Georgia, Azerbaijan, Türkiye, Iran, Russia, Moldova and Estonia. |
| `note` | VARCHAR | Remark on the code. |

### `dim_indicator`

Table, 43 rows. Indicators: most rankings have one, governance has six, innovation three, GDP per capita two, B-READY ten.

| column | type | description |
|---|---|---|
| `indicator_code` | VARCHAR | Code given by this project. |
| `ranking_code` | VARCHAR | Ranking. |
| `position` | INTEGER | Order for display. |
| `name_hy` | VARCHAR | Name in Armenian. |
| `name_en` | VARCHAR | Name in English. |
| `name_ru` | VARCHAR | Name in Russian. |
| `scale_min` | DOUBLE | Lowest possible score. Freedom in the World takes away up to four points for a forced change of the ethnic composition, so it goes below zero. NULL for growth, which has no lower limit. |
| `scale_max` | DOUBLE | Highest possible score, NULL for an amount without an upper limit. |
| `margin_level` | INTEGER | Confidence level of the bounds of the score in percent, NULL when there are no bounds or the source does not state the level. |
| `break_year` | INTEGER | First year of the present method when the publisher warns that earlier years are not comparable, otherwise NULL. |
| `unit` | VARCHAR | Unit of an indicator that is not a score: usd (US dollars at the exchange rate of the year), intl_usd (international dollars, at purchasing power parity), years, percent or ug_m3 (micrograms per cubic metre). NULL for a score. |
| `lower_is_better` | BOOLEAN | TRUE when the lowest value has the first place: inequality, risk, pollution, payments for health. |

### `dim_ranking`

Table, 25 rows. International rankings and indexes, and indicators by which countries are ranked. dim_indicator.lower_is_better says which end of the list is the first place.

| column | type | description |
|---|---|---|
| `ranking_code` | VARCHAR | Code given by this project. |
| `position` | INTEGER | Order for display. |
| `name_hy` | VARCHAR | Name in Armenian. |
| `name_en` | VARCHAR | Name in English. |
| `name_ru` | VARCHAR | Name in Russian. |
| `publisher_hy` | VARCHAR | Publisher in Armenian. |
| `publisher_en` | VARCHAR | Publisher in English. |
| `publisher_ru` | VARCHAR | Publisher in Russian. |
| `basis` | VARCHAR | What the index is made of: statistics, survey, experts or mixed. |
| `series_kind` | VARCHAR | editions: each year is as printed in the edition of that year. revised: the publisher recalculates all years in every release, so old reports show other values. |
| `licence` | VARCHAR | Licence of the publisher for the data. |
| `licence_url` | VARCHAR | Page with the licence. |
| `release` | VARCHAR | What this project publishes: open is in the released database, separate is a file of its own, local is only in a database built from files downloaded by the user, because the terms allow non-commercial use only. |
| `computes_place` | BOOLEAN | Whether a place missing in the source may be computed here. False when the publisher gives no places on purpose or its terms do not allow changes. |
| `method_url` | VARCHAR | Page about the index and its method. |
| `description_hy` | VARCHAR | What it measures and how to compare the years, in Armenian. |
| `description_en` | VARCHAR | What it measures and how to compare the years, in English. |
| `description_ru` | VARCHAR | What it measures and how to compare the years, in Russian. |

## Observations

### `observation`

Table, 119,980 rows. Scores and places of all countries. One row is one country in one year of one indicator in one file.

| column | type | description |
|---|---|---|
| `file_id` | VARCHAR | File. |
| `indicator_code` | VARCHAR | Indicator. |
| `country_code` | VARCHAR | Country or territory. |
| `data_year` | INTEGER | Year of the data in the source. The report may come out a year later. |
| `edition_year` | INTEGER | Year of the edition that printed the value, NULL when the publisher recalculates the whole series. |
| `score` | DOUBLE | Score as published, not rounded. |
| `score_lower` | DOUBLE | Lower bound of the score as published. |
| `score_upper` | DOUBLE | Upper bound of the score as published. |
| `rank_published` | INTEGER | Place given by the publisher. |
| `rank_lower` | INTEGER | Best place within the margin of error as published. |
| `rank_upper` | INTEGER | Worst place within the margin of error as published. |
| `rank_computed` | INTEGER | Place computed by this project from the published scores of all countries and territories in the file, for checks also where computes_place is false. Equal scores share the best place. The place to show is v_observation.rank. |
| `category` | VARCHAR | Group given by the publisher. Freedom in the World: F free, PF partly free, NF not free. NULL for the other rankings. |
| `source_name` | VARCHAR | Name of the country in the source. |
| `source_ref` | VARCHAR | Cell, line or record of the file with the score. |

## Translations

### `translation`

Table, 352 rows. Translation memory used by the dimensions and titles.

| column | type | description |
|---|---|---|
| `source_text` | VARCHAR | Text as published. |
| `source_lang` | VARCHAR | Language of the published text. |
| `hy` | VARCHAR | Armenian text. |
| `en` | VARCHAR | English text. |
| `ru` | VARCHAR | Russian text. |
| `method` | VARCHAR | Where the translation comes from: official, a model name, assistant or manual. |
| `reviewed` | BOOLEAN | TRUE only when a person has checked the translation. |

## Data quality

### `qc_summary`

Table, 18 rows. Results of the quality checks of the build.

| column | type | description |
|---|---|---|
| `check_name` | VARCHAR | Name of the check. |
| `status` | VARCHAR | OK, WARN (a property of the source) or ERROR (stops the build). |
| `details` | VARCHAR | Number of cases and an explanation. |

## Views

### `v_armenia`

View, 634 rows. Armenia in all rankings. Read the place together with n_countries: a place also moves when the list grows or other countries change.

| column | type | description |
|---|---|---|
| `ranking_code` | VARCHAR |  |
| `ranking_hy` | VARCHAR |  |
| `ranking_en` | VARCHAR |  |
| `ranking_ru` | VARCHAR |  |
| `indicator_code` | VARCHAR |  |
| `indicator_hy` | VARCHAR |  |
| `indicator_en` | VARCHAR |  |
| `indicator_ru` | VARCHAR |  |
| `data_year` | INTEGER |  |
| `edition_year` | INTEGER |  |
| `score` | DOUBLE |  |
| `unit` | VARCHAR |  |
| `lower_is_better` | BOOLEAN |  |
| `score_lower` | DOUBLE |  |
| `score_upper` | DOUBLE |  |
| `rank` | INTEGER |  |
| `n_countries` | BIGINT |  |
| `rank_source` | VARCHAR |  |
| `rank_lower` | INTEGER |  |
| `rank_upper` | INTEGER |  |
| `category` | VARCHAR |  |
| `break_year` | INTEGER |  |
| `rank_percent` | DOUBLE |  |
| `is_last_year` | BOOLEAN |  |
| `is_rank_comparable` | BOOLEAN |  |
| `source_url` | VARCHAR |  |

### `v_observation`

View, 119,980 rows. All scores and places with names in three languages. Values of replaced files are included: use v_observation_latest.

| column | type | description |
|---|---|---|
| `ranking_code` | VARCHAR |  |
| `ranking_hy` | VARCHAR |  |
| `ranking_en` | VARCHAR |  |
| `ranking_ru` | VARCHAR |  |
| `indicator_code` | VARCHAR |  |
| `indicator_hy` | VARCHAR |  |
| `indicator_en` | VARCHAR |  |
| `indicator_ru` | VARCHAR |  |
| `country_code` | VARCHAR |  |
| `country_hy` | VARCHAR |  |
| `country_en` | VARCHAR |  |
| `country_ru` | VARCHAR |  |
| `is_comparison` | BOOLEAN |  |
| `data_year` | INTEGER |  |
| `edition_year` | INTEGER |  |
| `score` | DOUBLE |  |
| `score_lower` | DOUBLE |  |
| `score_upper` | DOUBLE |  |
| `scale_min` | DOUBLE |  |
| `scale_max` | DOUBLE |  |
| `unit` | VARCHAR |  |
| `lower_is_better` | BOOLEAN |  |
| `margin_level` | INTEGER |  |
| `rank` | INTEGER |  |
| `rank_source` | VARCHAR |  |
| `rank_lower` | INTEGER |  |
| `rank_upper` | INTEGER |  |
| `rank_published` | INTEGER |  |
| `rank_computed` | INTEGER |  |
| `category` | VARCHAR |  |
| `break_year` | INTEGER |  |
| `n_countries` | BIGINT |  |
| `licence` | VARCHAR |  |
| `release` | VARCHAR |  |
| `released` | DATE |  |
| `downloaded_at` | TIMESTAMP WITH TIME ZONE |  |
| `is_latest` | BOOLEAN |  |
| `source_url` | VARCHAR |  |
| `file_id` | VARCHAR |  |
| `source_ref` | VARCHAR |  |

### `v_observation_latest`

View, 119,980 rows. One current value for each indicator, country and year, all of a year from one release: the starting point for analysis.

| column | type | description |
|---|---|---|
| `ranking_code` | VARCHAR |  |
| `ranking_hy` | VARCHAR |  |
| `ranking_en` | VARCHAR |  |
| `ranking_ru` | VARCHAR |  |
| `indicator_code` | VARCHAR |  |
| `indicator_hy` | VARCHAR |  |
| `indicator_en` | VARCHAR |  |
| `indicator_ru` | VARCHAR |  |
| `country_code` | VARCHAR |  |
| `country_hy` | VARCHAR |  |
| `country_en` | VARCHAR |  |
| `country_ru` | VARCHAR |  |
| `is_comparison` | BOOLEAN |  |
| `data_year` | INTEGER |  |
| `edition_year` | INTEGER |  |
| `score` | DOUBLE |  |
| `score_lower` | DOUBLE |  |
| `score_upper` | DOUBLE |  |
| `scale_min` | DOUBLE |  |
| `scale_max` | DOUBLE |  |
| `unit` | VARCHAR |  |
| `lower_is_better` | BOOLEAN |  |
| `margin_level` | INTEGER |  |
| `rank` | INTEGER |  |
| `rank_source` | VARCHAR |  |
| `rank_lower` | INTEGER |  |
| `rank_upper` | INTEGER |  |
| `rank_published` | INTEGER |  |
| `rank_computed` | INTEGER |  |
| `category` | VARCHAR |  |
| `break_year` | INTEGER |  |
| `n_countries` | BIGINT |  |
| `licence` | VARCHAR |  |
| `release` | VARCHAR |  |
| `released` | DATE |  |
| `downloaded_at` | TIMESTAMP WITH TIME ZONE |  |
| `is_latest` | BOOLEAN |  |
| `source_url` | VARCHAR |  |
| `file_id` | VARCHAR |  |
| `source_ref` | VARCHAR |  |

### `v_sources`

View, 33 rows. Inventory of the sources: every edition of every document with its address, size and checksum.

| column | type | description |
|---|---|---|
| `ranking_code` | VARCHAR |  |
| `document_id` | VARCHAR |  |
| `file_id` | VARCHAR |  |
| `edition_no` | INTEGER |  |
| `is_latest` | BOOLEAN |  |
| `is_listed` | BOOLEAN |  |
| `url` | VARCHAR |  |
| `page_url` | VARCHAR |  |
| `original_filename` | VARCHAR |  |
| `released` | DATE |  |
| `title_source` | VARCHAR |  |
| `title_hy` | VARCHAR |  |
| `title_en` | VARCHAR |  |
| `title_ru` | VARCHAR |  |
| `ext` | VARCHAR |  |
| `size_bytes` | BIGINT |  |
| `sha256` | VARCHAR |  |
| `downloaded_at` | TIMESTAMP WITH TIME ZONE |  |
| `local_path` | VARCHAR |  |
| `n_observations` | BIGINT |  |

### `v_translation_required`

View, 352 rows. Texts that must exist in three languages.

| column | type | description |
|---|---|---|
| `source_text` | VARCHAR |  |
