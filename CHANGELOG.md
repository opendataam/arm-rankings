# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions describe the code and
the schema; data snapshots are published separately under the tags `data-YYYY-MM-DD`.

## [Unreleased]

### Added

- First version of the collector and the database: nine rankings, 25 indicators, scores and places of all countries.
- Places are computed for the rankings whose publishers give none, and compared with the published ones for the others.
- The released database is built without V-Dem (CC BY-SA 4.0), whose rows are a separate Parquet file.
