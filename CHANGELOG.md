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
- GDP per capita of the World Bank, nominal and at purchasing power parity, since 1990, and eight territories of its list.
- Eight more rankings with an open licence: Gender Inequality Index, life expectancy, GDP growth, Human Capital Index Plus, out-of-pocket payments for health, PM2.5, INFORM Risk Index, Open Data Inventory.
- Collector for the Open Data Inventory. One file may hold indicators of several rankings.
- Column `dim_indicator.unit` for indicators that are not a score, also in the views; `scale_min` and `scale_max` are `NULL` where there is no limit.
- Column `dim_indicator.lower_is_better`, also in the views: the computed places follow it.
- A last year that most countries have not reported yet is left out of the World Bank indicators and counted in `skipped_value`.
- Open Budget Index of 2025: the scores of 81 countries from Factbase (GINC), which republishes the table of the survey. Its places are computed here.
- Columns `dim_ranking.release`, `dim_ranking.computes_place`, `dim_indicator.break_year` and `observation.category`, the last two and `release` also in the views.

### Changed

- `v_armenia.is_rank_comparable` is false also for a list more than 25 % longer than the last one.
- `rank` of `v_observation`, `v_observation_latest` and `v_armenia` is empty where the publisher gives no place and none may be computed.
