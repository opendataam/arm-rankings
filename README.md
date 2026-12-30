# Armenia in international rankings

**English** | [Հայերեն](README.hy.md) | [Русский](README.ru.md)

A reproducible collector, source archive and trilingual [DuckDB](https://duckdb.org/) database of nine international rankings with an open licence. It keeps the scores and places of all countries, not of Armenia alone, so that a place can be checked and compared.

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

<!-- stats:start -->
| Figure | Value |
|---|---|
| Collected on | 2026-12-30 |
| Source files | 9 |
| Rankings | 9 |
| Indicators | 25 |
| Countries and territories | 221 |
| Scores with places | 57,378 |
| Years of the data | 1990–2026 |
| Quality checks | 13 OK, 5 WARN |
<!-- stats:end -->

## Get the data

The database, the Parquet files and the source archive are attached to every [release](https://github.com/opendataam/arm-rankings/releases) with `SHA256SUMS`.

```bash
git clone https://github.com/opendataam/arm-rankings.git
cd arm-rankings
make install     # Python 3.12 environment, needs uv
make build       # the whole database from the files in data/raw, without the network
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
- `data/raw/`: the source files as downloaded
- `data/translations/`: translation memory, corrections and glossary
- `docs/`: documentation and notebooks in three languages

## License

- Code (`src/`, `scripts/`, `sql/`, `tests/`, `Makefile` and the code cells of the notebooks): [MIT](LICENSE).
- The scores and places keep the licence of their publisher: it is in the table above and in `dim_ranking.licence`. Credit the publisher.
- The rows of V-Dem are under CC BY-SA 4.0, which asks for the same licence of a database that contains them. A release therefore has them in a separate file, `arm_rankings-vdem-cc-by-sa.parquet`, and the released database is built without them. The database that `make build` creates contains them: if you publish it, publish it under CC BY-SA 4.0.
- What this project adds (computed places, names, structure, documentation): [CC BY 4.0](LICENSE-DATA). Credit: Armenia in international rankings, Open Data Armenia, <https://github.com/opendataam/arm-rankings>.
- This project does not replace the publications of the authors of the rankings and is not endorsed by them.
