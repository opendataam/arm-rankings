# Data quality

**English** | [Հայերեն](../hy/data_quality.md) | [Русский](../ru/data_quality.md)

Every build runs `sql/qc.sql` and stores the results in `qc_summary` (`make qc`). `ERROR` keeps the previous database in place; `WARN` is a property of the source and is explained below.

## Checks

| Check | What it verifies |
|---|---|
| `source_files`, `documents_downloaded` | the collection is not empty and every document has a file |
| `values_accounted` | every value of a file is loaded or left out with a reason |
| `indicators_present`, `armenia_last_year` | every indicator has values, Armenia has one in its last year |
| `scale`, `bounds`, `bounds_outside_scale` | a score lies within its scale and within its own bounds |
| `place_within_list` | a published place is not greater than the number of countries |
| `armenia_place` | the computed place of Armenia equals the published one in the last year |
| `computed_places` | the same comparison for all countries and years |
| `place_outside_bounds` | a published place lies within its published bounds |
| `comparison_countries` | the seven countries of the comparison have a value in the last year |
| `length_of_list`, `missing_years` | the number of countries and the row of years are even |
| `documents_removed`, `revised_values` | documents no longer collected, scores that differ between releases |
| `translation_coverage` | every name exists in three languages |

A country name that is not in `data/reference/aliases.csv`, a country that occurs twice, a changed header or a text in place of a number stop the build before these checks.

## Warnings of the current build

The counts are those of a database with all rankings. Without the ones for non-commercial use, as in a release, there are fewer.

- `computed_places`, 109 cases, 45 of them in the open rankings. The published place stays in `rank`. Nearly all differ by one: 36 in the World Happiness Report, 8 at the end of the Logistics Performance Index of 2023, 39 in the World Press Freedom Index, where countries with equal rounded scores get different places, among them Armenia in 2019 (published 61, computed 60), and 25 in the Open Budget Index up to 2015, some by two. The remaining one is Sri Lanka in the World Happiness Report, year 2018: the file gives place 120, between places 129 and 131, so it is probably a misprint for 130.
- `place_outside_bounds`, 2 cases of the Global Innovation Index 2026: inputs of Nigeria (place 128, bounds 123–127) and outputs of Sri Lanka (place 87, bounds 83–86). WIPO prints them so. The bounds show how the place moves under other weights and data, so do not read them as a range that always contains the place.
- `comparison_countries`, 11 gaps: Azerbaijan is not in the Logistics Performance Index of 2023, Iran and Russia are not in Business Ready 2025, Azerbaijan, Estonia, Georgia, Iran, Moldova and Russia are not in the Open Budget Index of 2025, Iran is not in the Open Data Inventory of 2026, Russia is not in the Travel and Tourism Development Index. Write "no data", not the last place.
- `length_of_list`, 23 cases. The list of the Human Development Index grew in 2000 and 2005, those of four governance indicators in 2003 or 2004. It became shorter in the World Happiness Report in 2022 and in the Logistics Performance Index in 2023. The Open Budget Index grew from 59 countries in 2006 to 125 in 2023, with four large steps, and fell to 81 in 2025, the Open Data Inventory from 125 in 2015 to 197 in 2026, the Gender Inequality Index from 64 in 1990 to 181 in 2025, the Human Capital Index from 114 in 2010 to 161 in 2025. Compare places across such a year only as a share of the list, `v_armenia.rank_percent`, and look at the score first.
- `missing_years`, 37 gaps. The Logistics Performance Index comes out irregularly, the governance indicators have no 1997, 1999 and 2001, the World Happiness Report has no value for 2013. E-government and the Open Budget Index come out every two or three years, the Open Data Inventory every two years since 2018, the Human Capital Index has every fifth year, and Travel and Tourism has three years only. Do not draw a line through a gap as if the years were there.

## How to read the figures

1. **A place moves without the country.** The list grows, and others change. Give the place with the number of countries and the score.
2. **Overlapping bounds mean no reliable difference.** Between 2012 and 2025 only two of the six governance indicators of Armenia left their earlier bounds: control of corruption and voice and accountability, both upwards.
3. **Computed places count every country and territory of the file**, also those without an ISO code. The World Bank lists 208 to 215 of them in the governance indicators, among them Jersey and Réunion. Counting only those with a code would put Armenia four to eight places higher, so such figures of other authors may differ from these.
4. **Places of past years are places in the current series.** The sources with `series_kind = 'revised'` recalculate the past; their old reports printed other places.
5. **Rankings are not independent.** The Corruption Perceptions Index uses V-Dem among its sources, and the governance indicators combine the assessments of many organisations. Several rankings that move together are not several confirmations.
6. **No cause is given.** The database says what has changed, not why.

## Known problems of the sources

- **Human Development Index**: 145 countries in 1990 and 193 now, so early places are not comparable (`is_rank_comparable`).
- **Global Innovation Index**: indicators and their sources change every year, which moves places by itself. The confidence level of the bounds is not stated. The file starts in 2020.
- **World Happiness Report**: the value is an average of three years; the first edition used surveys of 2005–2011, although the file describes all values in the same way. Bounds exist for the later years only.
- **Logistics Performance Index**: the confidence level of the bounds is not stated. The same indicator in the general World Bank database (source 2) has other years and fewer countries, so source 66 is used.
- **Liberal Democracy Index**: scores are rounded to three decimals, and countries with equal rounded scores share a place.
- **Business Ready**: 100 economies, one edition, no overall score and no published places. Nothing can be said about change yet.
- **Statistical Performance Indicators**: the list of 2016 was more than 10 % shorter than the present one.
- **E-Government Development Index**: Data360 has the scores without the places. The places computed here agree with the printed ones of Armenia for 2022 and 2024.
- **GDP per capita**: the nominal value depends on the exchange rate, so the place can move without a change of output. The last year holds fewer countries than the earlier ones, because some report late. The list includes territories such as Bermuda and Hong Kong. Other authors often use the figures of the IMF, whose list and values differ.
- **GDP growth**: the place changes a lot from year to year, and a high one after a fall only returns what was lost. Armenia was 147th of 210 in 2020 and 11th of 209 in 2022.
- **Human Capital Index Plus**: the World Development Indicators (`HD_HCIP_OVRL_TO`) hold an older version with other scores for 60 economies in 2025, Georgia has 207.3 there and 214.9 here. The table of the publisher is used.
- **Out-of-pocket payments for health**: the last year starts with a few countries, 22 in 2024. Such a year is left out and counted in `skipped_value`.
- **PM2.5**: an estimate from satellites and models, not a measurement. It differs from the stations of a city.
- **Gender Inequality Index, life expectancy**: from the file of the Human Development Index. Life expectancy of UNDP and of the World Bank differ, because the two take different revisions of the population estimates.
- **INFORM Risk Index**: scores with one decimal, so up to ten countries share a place. Data360 may be an edition behind the publisher.
- **Open Data Inventory**: the published places come from rounded scores. The 9th place of Armenia in 2015 was among 125 countries, without most of the developed ones.
- **Open Budget Index**: Armenia has been in the survey since 2021 only. The survey of 2025 covered 83 countries instead of 125, and 46 left it, among them Georgia, Sweden and the United States. So place 16 of 81 in 2025 is not a rise from 41 of 125 in 2023: among the 78 countries of both lists Armenia went from 18 to 16. The list has 81 of the 83 countries. Palestine is missing, with 15 points according to the press, and one more that is not known, so the place could differ by one.
- **Freedom in the World**: no places, only a score and a status in `category`. The source dates a value by the edition, here `data_year` is the year before it. The score can be below zero, Syria had -1 for 2014–2017.
- **World Press Freedom Index**: the method was replaced in 2022 (`break_year`), so do not compare scores and places across that year. The states of the Eastern Caribbean are one entry, `X_OECS`.
- **SDG Index**: scores since 2000, places since 2015. Ukraine has a score but no place.
- **Environmental Performance Index**: one edition. `epi_change` is the change of the score over ten years as calculated by the publisher.
- **Travel and Tourism Development Index**: three years of one release for the same 119 economies.

## Checking a value by hand

Find the value in `v_observation`: `file_id` names the file in `data/raw/files/` or `data/raw/local/`, `source_ref` the place in it: a sheet and cell (`CPI Historical!E83`), a line of a CSV file, or a country and year in a file of the World Bank API. `source_url` is the address it was downloaded from.
