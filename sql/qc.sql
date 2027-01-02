-- Quality checks. ERROR: the build is wrong and must not be published. WARN: a property of the source to be described
-- in docs/*/data_quality.md. Never turn an ERROR into a WARN to make the build pass.

INSERT INTO qc_summary
SELECT 'source_files', if(count(*) > 0, 'OK', 'ERROR'), count(*) || ' files, ' || coalesce(sum(size_bytes), 0) || ' bytes' FROM meta_file;

INSERT INTO qc_summary
SELECT 'documents_downloaded', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' documents without a downloaded file'
FROM meta_document d ANTI JOIN meta_document_file l USING (document_id);

INSERT INTO qc_summary
SELECT 'documents_removed', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' documents no longer collected, kept from the archive'
FROM meta_document WHERE NOT is_listed;

INSERT INTO qc_summary
SELECT 'indicators_present', if(count(*) = 0, 'OK', 'ERROR'),
       if(count(*) = 0, 'every indicator has values', 'no values: ' || string_agg(indicator_code, ', ' ORDER BY position))
FROM dim_indicator i ANTI JOIN observation o USING (indicator_code)
-- the parser of a file with several rankings checks itself that none of them is missing
WHERE i.ranking_code IN (SELECT ranking_code FROM meta_document);

INSERT INTO qc_summary
SELECT 'values_accounted', if(count(*) FILTER (WHERE n_source_values <> n_loaded + n_skipped) = 0, 'OK', 'ERROR'),
       sum(n_loaded) || ' values loaded, ' || sum(n_skipped) || ' left out with a reason, '
       || count(*) FILTER (WHERE n_source_values <> n_loaded + n_skipped) || ' files that do not add up'
FROM (SELECT p.n_source_values, (SELECT count(*) FROM observation o WHERE o.file_id = p.file_id) AS n_loaded,
             (SELECT coalesce(sum(n_values), 0) FROM skipped_value s WHERE s.file_id = p.file_id) AS n_skipped
      FROM meta_parse p);

INSERT INTO qc_summary
SELECT 'scale', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' scores outside the scale of the indicator'
FROM observation JOIN dim_indicator USING (indicator_code) WHERE score NOT BETWEEN scale_min AND scale_max;

INSERT INTO qc_summary
SELECT 'bounds', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' scores outside their own bounds, bounds in the wrong order or without a pair'
FROM observation
WHERE score NOT BETWEEN coalesce(score_lower, score) AND coalesce(score_upper, score) OR rank_lower > rank_upper
   OR (score_lower IS NULL) <> (score_upper IS NULL) OR (rank_lower IS NULL) <> (rank_upper IS NULL);

-- The bounds of a place come from simulations with other weights and data, so the place itself may lie outside of them.
INSERT INTO qc_summary
SELECT 'place_outside_bounds', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' published places outside their own bounds'
       || coalesce(': ' || string_agg(indicator_code || ' ' || data_year || ' ' || country_code, ', ' ORDER BY indicator_code, data_year, country_code), '')
FROM observation WHERE rank_published NOT BETWEEN rank_lower AND rank_upper;

INSERT INTO qc_summary
SELECT 'bounds_outside_scale', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' bounds of scores beyond the end of the scale'
FROM observation JOIN dim_indicator USING (indicator_code) WHERE score_lower < scale_min OR score_upper > scale_max;

INSERT INTO qc_summary
SELECT 'place_within_list', if(count(*) = 0, 'OK', 'ERROR'), count(*) || ' published places greater than the number of countries in the list'
FROM v_observation WHERE rank_published > n_countries;

INSERT INTO qc_summary
SELECT 'armenia_place', if(count(*) = 0, 'OK', 'ERROR'),
       if(count(*) = 0, 'the computed place of Armenia equals the published one in the last year of every indicator',
          string_agg(indicator_code || ': ' || rank_computed || ' instead of ' || rank_published, ', '))
FROM v_observation_latest
WHERE country_code = 'ARM' AND rank_published <> rank_computed
  AND (indicator_code, data_year) IN (SELECT (indicator_code, max(data_year)) FROM observation GROUP BY indicator_code);

INSERT INTO qc_summary
SELECT 'computed_places', if(count(*) = 0, 'OK', 'WARN'), coalesce(sum(n), 0) || ' published places that differ from the computed ones'
       || coalesce(': ' || string_agg(indicator_code || ' ' || n || ' (by up to ' || most || ')', ', ' ORDER BY indicator_code), '')
FROM (SELECT indicator_code, count(*) AS n, max(abs(rank_published - rank_computed)) AS most FROM observation
      WHERE rank_published <> rank_computed GROUP BY indicator_code);

INSERT INTO qc_summary
SELECT 'armenia_last_year', if(count(*) = 0, 'OK', 'WARN'),
       if(count(*) = 0, 'Armenia has a value in the last year of every indicator', 'no value of Armenia: ' || string_agg(indicator_code, ', '))
FROM (SELECT indicator_code, max(data_year) AS data_year FROM observation GROUP BY indicator_code) l
ANTI JOIN (SELECT * FROM observation WHERE country_code = 'ARM') a USING (indicator_code, data_year);

INSERT INTO qc_summary
SELECT 'comparison_countries', if(count(*) = 0, 'OK', 'WARN'),
       count(*) || ' gaps of the comparison countries in the last year of a ranking'
       || coalesce(': ' || string_agg(ranking_code || ' ' || country_code, ', ' ORDER BY ranking_code, country_code), '')
FROM (SELECT DISTINCT ranking_code, country_code
      FROM (SELECT indicator_code, max(data_year) AS data_year FROM observation GROUP BY indicator_code) l
      JOIN dim_indicator USING (indicator_code) CROSS JOIN (SELECT country_code FROM dim_country WHERE is_comparison) c
      ANTI JOIN observation o USING (indicator_code, data_year, country_code));

INSERT INTO qc_summary
SELECT 'length_of_list', if(count(*) = 0, 'OK', 'WARN'),
       count(*) || ' cases when the number of countries changed by more than 5 % from one year to the next'
       || coalesce(': ' || string_agg(indicator_code || ' ' || data_year || ' (' || previous || ' to ' || n || ')', ', ' ORDER BY indicator_code, data_year), '')
FROM (SELECT indicator_code, data_year, n, lag(n) OVER (PARTITION BY indicator_code ORDER BY data_year) AS previous
      FROM (SELECT indicator_code, data_year, count(*) AS n FROM v_observation_latest GROUP BY indicator_code, data_year))
WHERE abs(n - previous) > 0.05 * previous;

INSERT INTO qc_summary
SELECT 'missing_years', if(count(*) = 0, 'OK', 'WARN'),
       count(*) || ' gaps in the years of a ranking'
       || coalesce(': ' || string_agg(ranking_code || ' after ' || previous, ', ' ORDER BY ranking_code, data_year), '')
FROM (SELECT ranking_code, data_year, lag(data_year) OVER (PARTITION BY ranking_code ORDER BY data_year) AS previous
      FROM (SELECT DISTINCT ranking_code, data_year FROM observation JOIN dim_indicator USING (indicator_code)))
WHERE data_year > previous + 1;

INSERT INTO qc_summary
SELECT 'revised_values', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' scores that differ between releases'
FROM (SELECT 1 FROM observation GROUP BY indicator_code, country_code, data_year HAVING count(DISTINCT score) > 1);

INSERT INTO qc_summary
SELECT 'translation_coverage', if(count(*) = 0, 'OK', 'WARN'), count(*) || ' names without all three languages'
FROM (SELECT name_hy AS hy, name_en AS en, name_ru AS ru FROM dim_ranking
      UNION ALL SELECT publisher_hy, publisher_en, publisher_ru FROM dim_ranking
      UNION ALL SELECT description_hy, description_en, description_ru FROM dim_ranking
      UNION ALL SELECT name_hy, name_en, name_ru FROM dim_indicator
      UNION ALL SELECT name_hy, name_en, name_ru FROM dim_country
      UNION ALL SELECT title_hy, title_en, title_ru FROM meta_document)
WHERE hy IS NULL OR en IS NULL OR ru IS NULL;
