# Database

**English** | [Հայերեն](../hy/database.md) | [Русский](../ru/database.md)

## Layers

| Layer | Tables | Contents |
|---|---|---|
| Sources | `meta_document`, `meta_file`, `meta_document_file`, `meta_parse`, `skipped_value` | documents, files, their editions, what was read and what was left out |
| Dimensions | `dim_ranking`, `dim_indicator`, `dim_country`, `country_alias` | names in three languages, scales, licences, names used by the sources |
| Data | `observation` | scores and places of all countries |
| Service | `translation`, `qc_summary`, `meta_language` | translation memory, quality checks, languages |
| Views | `v_armenia`, `v_observation_latest`, `v_observation`, `v_sources`, `v_translation_required` | what to query |

Every column is described in the [data dictionary](../data_dictionary.md).

## Grain and identifiers

One row of `observation` is one country in one year of one indicator in one file; `source_ref` names the cell, the line or the record it was read from. `v_observation_latest` takes each year of an indicator from one release as a whole, so places of two releases never stand side by side.

Countries have ISO 3166-1 alpha-3 codes. Kosovo is `XKX`, and the Channel Islands, which the World Bank gives as one entry, are `CHI`. Territories without a code, which some rankings list separately, have codes of this project: `X_NORTHERN_CYPRUS`, `X_SOMALILAND`, `X_ZANZIBAR`, `X_WEST_BANK`, `X_GAZA`. A name is not a statement on the status of a territory.

## Year of the data and year of the edition

`data_year` is the year the source gives to the value. `edition_year` is the year of the report that printed it: the World Happiness Report 2026 describes the three years that end with 2025, and Freedom in the World 2026 describes 2025. `dim_indicator.break_year` is the first year of the present method when the publisher warns that earlier years are not comparable. `dim_ranking.series_kind` says how the past years should be read:

- `editions`: each year is as printed in its own edition (corruption, innovation, happiness, logistics, B-READY, e-government, open budget, freedom, press freedom, environment);
- `revised`: the publisher recalculates the whole series in every release (human development, governance, democracy, statistics, sustainable development, tourism, GDP and the other indicators of the World Bank, human capital, gender inequality, life expectancy, risk). `edition_year` is `NULL`, and the places of past years differ from those in old reports.

## Scores and amounts

`score` is a point on the scale of the indicator, from `scale_min` to `scale_max`. An indicator that is not a score has a `unit`: `usd`, `intl_usd`, `years`, `percent` or `ug_m3`, and an empty end of the scale where there is no limit. For a score `unit` is `NULL`.

A higher value is usually better. Where `lower_is_better` is true the first place has the lowest value: gender inequality, out-of-pocket payments for health, PM2.5 and risk.

## Places

`rank_published` is the place given by the publisher. `rank_computed` is counted here from the published scores over all countries and territories of the file; equal scores share the best place. `rank` in the views is the first one when it exists, otherwise the second, and `rank_source` tells which. Where `dim_ranking.computes_place` is false the second one is not used, and `rank` may be empty; Freedom in the World has a group in `category` instead. `rank_lower` and `rank_upper` are the bounds of the place, `score_lower` and `score_upper` those of the score, both as published; `dim_indicator.margin_level` is their confidence level when the source states it.

`v_armenia.is_rank_comparable` is false when the list of that year was more than 10 % shorter than the last one or more than 25 % longer: the score is still comparable, the place is not.

## Languages

`*_en`, `*_hy` and `*_ru` are the names in the three languages. Most names of countries come from CLDR (`translation.method = 'cldr-47'`), the other texts were written by an AI agent (`assistant`); `reviewed` is true only after a check by a person.

## Examples

Armenia and its neighbours in the last edition of the Corruption Perceptions Index:

```sql
SELECT country_en, score, score_lower, score_upper, rank, n_countries
FROM v_observation_latest
WHERE indicator_code = 'cpi' AND is_comparison AND data_year = 2025
ORDER BY rank;
```

Which indicators of governance have really changed since 2012? Only those whose margins do not overlap:

```sql
SELECT n.indicator_en, round(o.score, 1) AS score_2012, round(n.score, 1) AS score_2025,
       n.score_lower > o.score_upper OR n.score_upper < o.score_lower AS is_reliable_change
FROM v_armenia o JOIN v_armenia n USING (indicator_code)
WHERE o.ranking_code = 'wgi' AND o.data_year = 2012 AND n.data_year = 2025
ORDER BY 4 DESC, 1;
```

Places in human development in the years when the list was long enough:

```sql
SELECT data_year, score, rank, n_countries
FROM v_armenia
WHERE indicator_code = 'hdi' AND is_rank_comparable
ORDER BY data_year;
```

Who stands next to Armenia in the last edition of the Global Innovation Index?

```sql
SELECT o.rank, o.country_en, round(o.score, 1) AS score
FROM v_observation_latest o JOIN v_armenia a USING (indicator_code, data_year)
WHERE a.indicator_code = 'gii' AND a.is_last_year AND abs(o.rank - a.rank) <= 3
ORDER BY o.rank;
```
