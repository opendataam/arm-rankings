# Sources

**English** | [Հայերեն](../hy/sources.md) | [Русский](../ru/sources.md)

## Publishers and files

One file is taken for each ranking, from its publisher where the publisher gives a file. The addresses are in `DOCUMENTS` of `src/arm_rankings/config.py`; the project pages of the rankings are not collected.

| Ranking | Taken from | Format | What is read |
|---|---|---|---|
| [Human Development Index](https://hdr.undp.org/data-center/documentation-and-downloads) | UNDP, complete time series of the 2026 report | CSV, Windows-1252 | `hdi_1990`–`hdi_2025` and the place of the last year |
| [Corruption Perceptions Index](https://www.transparency.org/en/cpi/2025) | Transparency International, results of 2025 | XLSX | sheet `CPI Historical`: score, place, bounds |
| [Global Innovation Index](https://www.wipo.int/gii-ranking/en/) | WIPO, data of the ranking pages | CSV | overall index, inputs, outputs: score, place, bounds of the place |
| [Worldwide Governance Indicators](https://www.worldbank.org/en/publication/worldwide-governance-indicators) | World Bank API, source 3 | JSON | six scores from 0 to 100 and their bounds |
| [World Happiness Report](https://www.worldhappiness.report/data-sharing/) | data for figure 2.1 of the 2026 report | XLSX | life evaluation, place, bounds |
| [Liberal Democracy Index](https://ourworldindata.org/grapher/liberal-democracy-index) | V-Dem version 16, prepared by Our World in Data | CSV | the central estimate |
| [Logistics Performance Index](https://datacatalog.worldbank.org/search/dataset/0038649) | World Bank API, source 66 | JSON | overall score, place, bounds of both |
| [Statistical Performance Indicators](https://www.worldbank.org/en/programs/statistical-performance-indicators) | World Bank API, source 2 | JSON | overall score |
| [Business Ready](https://www.worldbank.org/en/businessready) | World Bank API, source 2 | JSON | scores of the ten topics |

The names of rankings, countries and documents exist in the sources in English only. Armenian and Russian names are added here.

## What is left out

- Averages of regions and groups, and V-Dem years before 1991: counted in `skipped_value`.
- Other columns of the same files: components of human development, sources of the corruption index, factors that explain happiness, and the components of logistics.
- Rankings whose terms restrict reuse or were not found: press freedom (RSF), Freedom in the World (Freedom House), peace (IEP), sustainable development (SDSN), economic freedom (Fraser, Heritage), budget openness (IBP), e-government (UN). They can be added after the terms are clear or the publisher agrees.
- Henley Passport Index: its terms allow copies for personal use only.
- Doing Business: closed by the World Bank, which now publishes Business Ready.
- Collections of other publishers' rankings and ratings made from the votes of site visitors.

## Collection

`make catalog` writes the list of documents to `data/catalog/documents.json`, and `make fetch` downloads them to `data/raw/files/`, four at a time. The collector names itself in the User-Agent, pauses between requests to one site, repeats only transient errors and asks for a file again only if it has changed.

The World Bank API answers with one record for each value. The collector asks for three indicators at a time and stores the answers as one compact file, one line for each country and year; empty values and the date of the answer are dropped, so an unchanged source gives an unchanged file. The catalogue holds the address of the first request, the others are in `config.py`.

## Provenance and integrity

Files are stored under the first 16 characters of their SHA-256; the original name and address are in the catalogue. A file is checked by content before it is accepted, and by checksum before every build. A file replaced under the same address becomes a new edition, and a document that is no longer collected stays in the archive with `is_listed = false`. The [inventory](inventory.md) lists all of them.
