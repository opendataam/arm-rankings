# Sources

**English** | [Հայերեն](../hy/sources.md) | [Русский](../ru/sources.md)

## Publishers and files

Each ranking is taken from its publisher where the publisher gives a file, otherwise from the World Bank, which republishes indexes of other organisations in Data360. One file holds all years, except for press freedom, which has a file for each edition, and the Open Budget Index, whose edition of 2025 is in a second file. The addresses are in `DOCUMENTS` of `src/arm_rankings/config.py`; the project pages of the rankings are not collected.

| Ranking | Taken from | Format | What is read |
|---|---|---|---|
| [Human Development Index](https://hdr.undp.org/data-center/documentation-and-downloads) | UNDP, complete time series of the 2026 report | CSV, Windows-1252 | `hdi_1990`–`hdi_2025` and the place of the last year; `gii_…` with its place, the Gender Inequality Index; `le_…`, life expectancy |
| [Corruption Perceptions Index](https://www.transparency.org/en/cpi/2025) | Transparency International, results of 2025 | XLSX | sheet `CPI Historical`: score, place, bounds |
| [Global Innovation Index](https://www.wipo.int/gii-ranking/en/) | WIPO, data of the ranking pages | CSV | overall index, inputs, outputs: score, place, bounds of the place |
| [Worldwide Governance Indicators](https://www.worldbank.org/en/publication/worldwide-governance-indicators) | World Bank API, source 3 | JSON | six scores from 0 to 100 and their bounds |
| [World Happiness Report](https://www.worldhappiness.report/data-sharing/) | data for figure 2.1 of the 2026 report | XLSX | life evaluation, place, bounds |
| [Liberal Democracy Index](https://ourworldindata.org/grapher/liberal-democracy-index) | V-Dem version 16, prepared by Our World in Data | CSV | the central estimate |
| [Logistics Performance Index](https://datacatalog.worldbank.org/search/dataset/0038649) | World Bank API, source 66 | JSON | overall score, place, bounds of both |
| [Statistical Performance Indicators](https://www.worldbank.org/en/programs/statistical-performance-indicators) | World Bank API, source 2 | JSON | overall score |
| [Business Ready](https://www.worldbank.org/en/businessready) | World Bank API, source 2 | JSON | scores of the ten topics |
| [E-Government Development Index](https://data360.worldbank.org/en/dataset/UN_EGDI) | Data360 of the World Bank, from the UN | JSON | score from 0 to 1 |
| [Open Budget Index](https://data360.worldbank.org/en/dataset/IBP_OBS) | Data360, from the International Budget Partnership; the edition of 2025 from [Factbase](https://www.factbase.org/charts/ibp_obs_open_budget_index/) | JSON | score and place, for 2025 the score only |
| [Freedom in the World](https://data360.worldbank.org/en/dataset/FH_FIW) | Data360, from Freedom House | JSON | total score and status |
| [World Press Freedom Index](https://rsf.org/en/index) | RSF, editions 2013–2026 | CSV | score, place |
| [SDG Index](https://dashboards.sdgindex.org/downloads) | SDSN, database of the 2026 report | XLSX | sheets `Backdated SDG Index` and `Backdated - Ranks over time`: score, place |
| [Environmental Performance Index](https://epi.yale.edu/2026/downloads) | Yale University, results of 2026 | XLSX | sheet `data`: score, place, change of the score over ten years |
| [Travel and Tourism Development Index](https://data360.worldbank.org/en/dataset/WEF_TTDI) | Data360, from the World Economic Forum | JSON | score and place |
| [GDP per capita](https://data.worldbank.org/indicator/NY.GDP.PCAP.CD) | World Bank API, source 2 | JSON | nominal and PPP values in current dollars; in the same file GDP growth, out-of-pocket payments for health and PM2.5 |
| [Human Capital Index Plus](https://datacatalog.worldbank.org/search/dataset/0067030) | World Bank, data catalogue | CSV | `hcip_mf`, the total for both sexes |
| [INFORM Risk Index](https://data360.worldbank.org/en/dataset/DRMKC_INFORM) | Data360, from the European Commission | JSON | score |
| [Open Data Inventory](https://odin.opendatawatch.com/rankings) | Open Data Watch, the interface behind the tables of its site | JSON | overall score and place of every edition |

## Rankings for non-commercial use

The terms of six rankings allow non-commercial use only: open budget, Freedom in the World, press freedom, the SDG Index, the environmental index, and travel and tourism. `release` in `data/reference/rankings.csv` is `local` for them. Their files go to `data/raw/local/`, which is not in git, and neither the files nor the values are in a release. `make catalog fetch build` adds them to a database of your own; `make build` in a fresh clone goes on without them and says so in the log. Read the terms at `dim_ranking.licence_url` before you use the values, and name the publisher.

Three of the publishers do not allow changes or give no places on purpose. `computes_place` is false for five of the six, and a place missing in the source stays empty in `rank`. The exception is the Open Budget Index: its places of 2025 are computed here.

The names of rankings, countries and documents exist in the sources in English only. Armenian and Russian names are added here.

## What is left out

- Averages of regions and groups, and V-Dem years before 1991: counted in `skipped_value`.
- Other columns of the same files: components of human development, sources of the corruption index, factors that explain happiness, and the components of logistics.
- Editions the source does not have yet: Data360 ends with 2024 for e-government, although the publisher has a newer one.
- Global Peace Index (IEP): the data are given only after a form with a name and an e-mail address.
- Economic freedom (Fraser, Heritage), the gender gap of the World Economic Forum: the sites refuse automated requests, and Fraser reserves all rights.
- Rule of Law Index of the World Justice Project: no terms of reuse were found, and Data360 has no values of Armenia.
- Global Cybersecurity Index (ITU): the publisher gives groups of countries, not places.
- Earlier editions of the Environmental Performance Index: every edition has its own method.
- Henley Passport Index: its terms allow copies for personal use only.
- Doing Business: closed by the World Bank, which now publishes Business Ready.
- Collections of other publishers' rankings and ratings made from the votes of site visitors.

## Collection

`make catalog` writes the list of documents to `data/catalog/documents.json`, and `make fetch` downloads them to `data/raw/files/`, four at a time. The collector names itself in the User-Agent, pauses between requests to one site, repeats only transient errors and asks for a file again only if it has changed.

The World Bank API answers with one record for each value. The collector asks for three indicators at a time and stores the answers as one compact file, one line for each country and year; empty values and the date of the answer are dropped, so an unchanged source gives an unchanged file. The catalogue holds the address of the first request, the others are in `config.py`.

Data360 answers in pages. The collector reads them to the last one and stores one line for each country and year with the values as printed. It stops if the answer has a breakdown or two different values for one country and year.

Factbase of the Global Institute for National Capability (GINC) republishes the table of the Open Budget Survey in the page of a chart. Only the edition of 2025 is taken from it, because Data360 does not have it and the site of the publisher refuses automated requests. Its 916 values for the years before are the same as in Data360, to the second decimal, and are left out.

## Provenance and integrity

Files are stored under the first 16 characters of their SHA-256; the original name and address are in the catalogue. A file is checked by content before it is accepted, and by checksum before every build. A file replaced under the same address becomes a new edition, and a document that is no longer collected stays in the archive with `is_listed = false`. The [inventory](inventory.md) lists all of them.
