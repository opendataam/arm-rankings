-- Views. Names start with v_, every view has a comment.

CREATE VIEW v_sources AS
SELECT d.ranking_code, l.document_id, l.file_id, l.edition_no, l.is_latest, d.is_listed, d.url, d.page_url, d.original_filename, d.released,
       d.title_source, d.title_hy, d.title_en, d.title_ru, f.ext, f.size_bytes, f.sha256, f.downloaded_at, f.local_path,
       (SELECT count(*) FROM observation o WHERE o.file_id = l.file_id) AS n_observations
FROM meta_document_file l JOIN meta_document d USING (document_id) JOIN meta_file f USING (file_id);
COMMENT ON VIEW v_sources IS 'Inventory of the sources: every edition of every document with its address, size and checksum.';

CREATE VIEW v_observation AS
SELECT i.ranking_code, r.name_hy AS ranking_hy, r.name_en AS ranking_en, r.name_ru AS ranking_ru,
       o.indicator_code, i.name_hy AS indicator_hy, i.name_en AS indicator_en, i.name_ru AS indicator_ru,
       o.country_code, c.name_hy AS country_hy, c.name_en AS country_en, c.name_ru AS country_ru, c.is_comparison,
       o.data_year, o.edition_year, o.score, o.score_lower, o.score_upper, i.scale_min, i.scale_max, i.unit, i.lower_is_better, i.margin_level,
       coalesce(o.rank_published, if(r.computes_place, o.rank_computed, NULL)) AS rank,
       CASE WHEN o.rank_published IS NOT NULL THEN 'publisher' WHEN r.computes_place THEN 'computed' END AS rank_source,
       o.rank_lower, o.rank_upper, o.rank_published, o.rank_computed, o.category, i.break_year,
       count(*) OVER (PARTITION BY o.file_id, o.indicator_code, o.data_year) AS n_countries,
       r.licence, r.release, s.released, s.downloaded_at, s.is_latest, s.url AS source_url, o.file_id, o.source_ref
FROM observation o
JOIN dim_indicator i USING (indicator_code)
JOIN dim_ranking r USING (ranking_code)
JOIN dim_country c USING (country_code)
JOIN v_sources s USING (file_id);
COMMENT ON VIEW v_observation IS 'All scores and places with names in three languages. Values of replaced files are included: use v_observation_latest.';

CREATE VIEW v_observation_latest AS
-- One file for each indicator and year: places of two releases are never mixed.
WITH chosen AS (
    SELECT indicator_code, data_year, arg_max(file_id, (coalesce(released, downloaded_at::DATE), is_latest, downloaded_at, file_id)) AS file_id
    FROM v_observation GROUP BY indicator_code, data_year
)
SELECT o.* FROM v_observation o SEMI JOIN chosen USING (indicator_code, data_year, file_id);
COMMENT ON VIEW v_observation_latest IS 'One current value for each indicator, country and year, all of a year from one release: the starting point for analysis.';

CREATE VIEW v_armenia AS
SELECT ranking_code, ranking_hy, ranking_en, ranking_ru, indicator_code, indicator_hy, indicator_en, indicator_ru, data_year, edition_year,
       score, unit, lower_is_better, score_lower, score_upper, rank, n_countries, rank_source, rank_lower, rank_upper, category, break_year,
       round(100.0 * rank / n_countries, 1) AS rank_percent,
       data_year = max(data_year) OVER (PARTITION BY indicator_code) AS is_last_year,
       -- the list was much shorter or longer then: places are not comparable with those of the last year
       n_countries / arg_max(n_countries, data_year) OVER (PARTITION BY indicator_code) BETWEEN 0.9 AND 1.25 AS is_rank_comparable,
       source_url
FROM v_observation_latest WHERE country_code = 'ARM';
COMMENT ON VIEW v_armenia IS 'Armenia in all rankings. Read the place together with n_countries: a place also moves when the list grows or other countries change.';

CREATE VIEW v_translation_required AS
SELECT name_en AS source_text FROM dim_ranking
UNION SELECT publisher_en FROM dim_ranking
UNION SELECT description_en FROM dim_ranking
UNION SELECT name_en FROM dim_indicator
UNION SELECT name_en FROM dim_country
UNION SELECT title_source FROM meta_document;
COMMENT ON VIEW v_translation_required IS 'Texts that must exist in three languages.';
