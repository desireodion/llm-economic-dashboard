-- Act 3: what task mix were models being used to create each year (cummulative modality share)
-- Exploratory: total downloads by their merged modality
WITH labeled AS (
    SELECT EXTRACT(YEAR FROM created)::int AS created_year,
           CASE
             WHEN merged_modality LIKE '%Undocumented%'   THEN 'Undocumented'
             WHEN merged_modality LIKE '%Embed/Class%'    THEN 'Embeddings & classification'
             WHEN merged_modality LIKE '%Video%'          THEN 'Video'
             WHEN split_part(merged_modality, ' --> ', 1) LIKE '%+%'
                                                          THEN 'Multimodal'
             WHEN merged_modality LIKE '%Audio%'          THEN 'Audio & speech'
             WHEN merged_modality = 'Text --> Text'       THEN 'Text generation'
             WHEN merged_modality LIKE '%--> Image'       THEN 'Image generation'
             WHEN merged_modality LIKE 'Tabular --> Tabular' THEN 'Tabular Data'
             ELSE 'Other combinations'
           END AS task_group,
           "downloadsAllTime" AS downloads
    FROM model_downloads
),
by_year AS (
    SELECT COUNT(*) AS n_models, created_year, task_group, SUM(downloads) AS downloads
    FROM labeled
    GROUP BY 2, 3
)
SELECT created_year, n_models, task_group, downloads,
       ROUND(100.0 * downloads / SUM(downloads) OVER (PARTITION BY created_year), 1) AS share_pct
FROM by_year
ORDER BY created_year, share_pct DESC;

