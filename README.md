# Armenia in international rankings

**English** | [Հայերեն](README.hy.md) | [Русский](README.ru.md)

A reproducible collector, source archive and trilingual [DuckDB](https://duckdb.org/) database of twenty-five international rankings. Nineteen of them have an open licence and are in the releases; six allow non-commercial use only, and the collector gets them for a database of your own. It keeps the scores and places of all countries, not of Armenia alone, so that a place can be checked and compared.

| Ranking | Publisher | Based on | Years of the data | Licence of the publisher |
|---|---|---|---|---|
| Human Development Index | UNDP | statistics | 1990–2025 | CC BY 3.0 IGO |
| Corruption Perceptions Index | Transparency International | experts and business people | 2012–2025 | CC BY 4.0 |
| Global Innovation Index, with its inputs and outputs | WIPO | statistics and surveys | 2020–2026 | CC BY 4.0 |
| Worldwide Governance Indicators, six indicators | World Bank | assessments of other organisations | 1996–2025 | CC BY 4.0 |
| World Happiness Report, life evaluation | Wellbeing Research Centre at the University of Oxford and partners | survey of the population | 2011–2025 | CC BY 4.0 |
| Liberal Democracy Index | V-Dem, prepared by Our World in Data | experts | 1991–2025 | **CC BY-SA 4.0** |
| Logistics Performance Index | World Bank | survey of logistics professionals | 2007–2023, seven editions | CC BY 4.0 |
| Statistical Performance Indicators | World Bank | statistics | 2016–2024 | CC BY 4.0 |
| Business Ready (B-READY), ten topics | World Bank | laws, services, survey of firms | 2025 | CC BY 4.0 |
| E-Government Development Index | United Nations | statistics and assessment of sites | 2003–2024, twelve editions | CC BY 4.0 |
| GDP per capita, nominal and PPP | World Bank | statistics | 1990–2025 | CC BY 4.0 |
| GDP growth | World Bank | statistics | 1990–2025 | CC BY 4.0 |
| Human Capital Index Plus (HCI+) | World Bank | statistics | 2010, 2015, 2020, 2025 | CC BY 4.0 |
| Out-of-pocket payments for health | World Bank, WHO data | statistics | 2000–2023 | CC BY 4.0 |
| Fine particles PM2.5 in the air | World Bank, Global Burden of Disease | estimates | 1990–2023 | CC BY 4.0 |
| Gender Inequality Index | UNDP | statistics | 1990–2025 | CC BY 3.0 IGO |
| Life expectancy at birth | UNDP | statistics | 1990–2025 | CC BY 3.0 IGO |
| INFORM Risk Index | European Commission, INFORM | mixed | 2016–2025 | CC BY 4.0 |
| Open Data Inventory (ODIN) | Open Data Watch | assessors | 2015–2026 | CC BY 4.0 |
| Open Budget Index | International Budget Partnership | experts | 2006–2023, nine editions | non-commercial, educational* |
| Freedom in the World, score and status | Freedom House | experts | 2012–2025 | non-commercial* |
| World Press Freedom Index | Reporters Without Borders | count of abuses, survey of specialists | 2013–2026 | non-commercial, no changes* |
| SDG Index | UN SDSN | statistics | 2000–2025 | CC BY-NC-ND 4.0* |
| Environmental Performance Index | Yale and Columbia universities | statistics | 2026 | CC BY-NC-SA 4.0* |
| Travel and Tourism Development Index | World Economic Forum | statistics and survey | 2019, 2021, 2024 | CC BY-NC-ND 4.0* |

\* Neither in git nor in a release: `make catalog fetch build` downloads them from the publishers. The figures below are for the nineteen open rankings.

<!-- stats:start -->
| Figure | Value |
|---|---|
| Collected on | 2027-01-02 |
| Source files | 14 |
| Rankings | 19 |
| Indicators | 36 |
| Countries and territories | 229 |
| Scores with places | 108,691 |
| Years of the data | 1990–2026 |
| Quality checks | 13 OK, 5 WARN |
<!-- stats:end -->

## Get the data

The database, the Parquet files and the source archive are attached to every [release](https://github.com/opendataam/arm-rankings/releases) with `SHA256SUMS`.

```bash
git clone https://github.com/opendataam/arm-rankings.git
cd arm-rankings
make install     # Python 3.12 environment, needs uv
make build       # the nineteen open rankings from the files in data/raw, without the network
make catalog fetch build    # all twenty-five, the files are downloaded from the publishers
make download    # or the database of the latest release, without V-Dem
```

## Query

Where does Armenia stand today?

```sql
SELECT indicator_en, data_year, round(score, 2) AS score, rank, n_countries, rank_source
FROM v_armenia
WHERE is_last_year
ORDER BY rank_percent;
```

Always read `rank` together with `n_countries`, and the score together with its bounds: a place also moves when the list grows or when other countries change. `rank_source` tells whether the publisher gives the place or this project computed it from the published scores. `v_observation_latest` has the same for all countries. Read [data quality](docs/en/data_quality.md) before drawing conclusions.

## Build

```bash
make all         # catalog, fetch, build, translate, build, docs, notebook, snapshot
make build qc    # rebuild from the local sources and show the quality checks
```

## Documentation

- [Sources](docs/en/sources.md): what is collected, from where, and what is not
- [Database](docs/en/database.md): tables, views, identifiers, examples
- [Data quality](docs/en/data_quality.md): checks, known problems, how to read the figures
- [Maintenance](docs/en/maintenance.md): updating, new editions, releases
- [Data dictionary](docs/data_dictionary.md) and [source inventory](docs/en/inventory.md), both generated
- [Notebook with examples](docs/en/examples.ipynb)

## Repository layout

- `src/arm_rankings/`: collector, parsers, build, translation, documentation, snapshots and releases
- `sql/`: schema, views and quality checks
- `data/reference/`: rankings, indicators, countries and the names the sources use for them
- `data/catalog/`: documents and files with addresses and SHA-256
- `data/raw/`: the source files as downloaded, those for non-commercial use in `local/`, outside git
- `data/translations/`: translation memory, corrections and glossary
- `docs/`: documentation and notebooks in three languages

## License

- Code (`src/`, `scripts/`, `sql/`, `tests/`, `Makefile` and the code cells of the notebooks): [MIT](LICENSE).
- The scores and places keep the licence of their publisher: it is in the table above and in `dim_ranking.licence`. Credit the publisher.
- The rows of V-Dem are under CC BY-SA 4.0, which asks for the same licence of a database that contains them. A release therefore has them in a separate file, `arm_rankings-vdem-cc-by-sa.parquet`, and the released database is built without them. The database that `make build` creates contains them: if you publish it, publish it under CC BY-SA 4.0.
- The rankings marked with an asterisk may be used for non-commercial purposes only, on the terms of their publishers (`dim_ranking.licence_url`). A database that contains them must not be published as open data.
- What this project adds (computed places, names, structure, documentation): [CC BY 4.0](LICENSE-DATA). Credit: Armenia in international rankings, Open Data Armenia, <https://github.com/opendataam/arm-rankings>.
- This project does not replace the publications of the authors of the rankings and is not endorsed by them.
