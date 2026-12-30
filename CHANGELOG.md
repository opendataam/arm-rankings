# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions describe the code and
the schema; data snapshots are published separately under the tags `data-YYYY-MM-DD`.

## [Unreleased]

### Added

- First version of the collector and the database: nine rankings, 25 indicators, scores and places of all countries.
- Places are computed for the rankings whose publishers give none, and compared with the published ones for the others.
- The released database is built without V-Dem (CC BY-SA 4.0), whose rows are a separate Parquet file.
- Seven more rankings: E-Government Development Index with an open licence, and six for non-commercial use, which are only in a database built from files you download yourself: Open Budget Index, Freedom in the World, World Press Freedom Index, SDG Index, Environmental Performance Index, Travel and Tourism Development Index.
- Collector for the Data360 API of the World Bank.
- Columns `dim_ranking.release`, `dim_ranking.computes_place`, `dim_indicator.break_year` and `observation.category`, the last two and `release` also in the views.

### Changed

- `rank` of `v_observation`, `v_observation_latest` and `v_armenia` is empty where the publisher gives no place and none may be computed.
