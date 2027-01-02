# Maintenance

**English** | [Հայերեն](../hy/maintenance.md) | [Русский](../ru/maintenance.md)

## Updating the data

```bash
make catalog fetch       # new and changed files
make build               # fails on an unknown layout and leaves the previous database in place
make translate           # only missing texts, with LM Studio
make build qc            # final database and its checks
make docs notebook test
make snapshot
```

`make all` runs the whole sequence without the tests.

## Calendar

| When | What comes out |
|---|---|
| February | Corruption Perceptions Index |
| March | World Happiness Report, a new version of V-Dem, Freedom in the World |
| May, June | World Press Freedom Index, SDG Index |
| July, revised during the year | GDP per capita and growth, out-of-pocket payments for health, PM2.5 |
| September | Worldwide Governance Indicators, Global Innovation Index |
| Once a year, no fixed month | Human Development Index with gender inequality and life expectancy (4 December in 2026), INFORM Risk Index, Statistical Performance Indicators |
| Every two years | E-Government Development Index (even years), Open Data Inventory (December of even years), Open Budget Index (odd years), Environmental Performance Index (even years) |
| Irregularly | Logistics Performance Index, Business Ready, Travel and Tourism Development Index |

The files of V-Dem and of the World Bank, Data360 included, keep their address: `make catalog fetch` finds the new version. Correct the version in `title` and the date in `released` then. When Data360 has the Open Budget Index for 2025, take the line of Factbase out of `DOCUMENTS`, its file out of the catalogue and the rule for it out of `parsers/obs.py`: otherwise the later download wins, and the places of the publisher are lost. The others get a new address with every edition:

1. Add a line to `DOCUMENTS` in `src/arm_rankings/config.py` with the new address and the date of release. Keep the old line: the previous edition stays in the database, and `v_observation_latest` takes every year from the newest one.
2. Run `make catalog fetch build qc`. The header of the Human Development Index names the year of the place, and the sheets of the workbooks may be renamed; the parser stops if so.
3. Compare the place of Armenia with the page of the publisher, add it to `KNOWN` in `tests/test_database.py`, and update the years in the README files.

## A new ranking

Check the licence first: the release is public. The column `release` of `data/reference/rankings.csv` says what may be published: `open`, `separate` for a share-alike licence, which gets a file of its own in the release, or `local` for terms that allow non-commercial use only. The files of a `local` ranking go to `data/raw/local/` and are neither in git nor in a release. Put 0 in `computes_place` if the terms do not allow changes or the publisher gives no places on purpose, and the first year of the present method in `break_year` of `indicators.csv` if the publisher warns against comparing earlier years. Then add a row to `data/reference/rankings.csv` and `indicators.csv`, a line to `DOCUMENTS`, a parser to `src/arm_rankings/parsers/` and the names of its countries to `aliases.csv`.

## Translations

`make translate` sends missing texts to the local LM Studio server (`lms server start`, model `translategemma-12b-it`) and stores the answers in `data/translations/labels.csv`. Answers in the wrong script, questions and repeated prompts are rejected and the field stays empty. `make translate OFFLINE=1` only adds the missing texts to the file. Corrections go to `data/translations/overrides.csv`; the rules are in [GLOSSARY.md](../../data/translations/GLOSSARY.md).

## New layouts

`LayoutError` names the file and the cell or line. Look at it, add the narrowest rule to the module of the ranking in `src/arm_rankings/parsers/`, and a test with a small synthetic file to `tests/test_parsers.py`. A value that is not loaded goes to `skipped` with a reason. An unknown country name gets a row in `aliases.csv`: check that it is not another country with a similar name. Then rebuild the whole database and compare several values with the source.

## Schema

Tables are in `sql/schema.sql`, views in `sql/views.sql`, checks in `sql/qc.sql`. Migrations are not needed: the database is always rebuilt. Other projects read the `v_` views, so a removed or renamed column belongs in `CHANGELOG.md`.

## Releases

```bash
make snapshot            # Parquet files, the database of the open rankings and the file of V-Dem, all verified
make release             # files, checksums and notes in data/release/
```

`make release` needs a committed tree and prints the `gh release create` command. The tag is `data-YYYY-MM-DD`, the date of the collection.
