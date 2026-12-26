-- Standardizing mixed casing to avoid errors when merging tables
UPDATE pricing_cal
SET provider = LOWER(provider)
WHERE LOWER(provider) IN ('mistral', 'google', 'meta', 'anthropic', 'openai', 'deepseek')

-- changing column type
ALTER TABLE price_at_fixed_performance
    ALTER COLUMN release_date TYPE DATE USING release_date::date;

ALTER TABLE events
    ALTER COLUMN event_date TYPE DATE USING event_date::date;

ALTER TABLE hf_downloads_by_developer
    RENAME COLUMN downloads TO download_shares;

-- Noticing mixed casing in price_history and pricing_cal tables 
SELECT provider AS original_name,
       lower(btrim(provider)) AS normalized_name,
       count(*) AS row_count
FROM public.price_history
GROUP BY 1, 2
ORDER BY 2, 1;

-- checking if update was successful
SELECT DISTINCT provider
FROM pricing_cal

-- cheacking if uploaded correctly
SELECT source, tier, COUNT(*) FROM price_records GROUP BY 1,2;

SELECT DISTINCT(quarter)
FROM hf_downloads_by_developer

-- checking for similar data
-- integrity check: any fixed-performance model missing from price_records?
SELECT p.model_name
FROM price_at_fixed_performance p
LEFT JOIN price_records r ON p.model_name = r.model_name
WHERE r.model_name IS NULL;

ALTER TABLE model_downloads ADD COLUMN snapshot_date DATE;
TRUNCATE model_downloads;

SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'model_downloads'
ORDER BY ordinal_position;

ALTER TABLE model_downloads ADD PRIMARY KEY (model);

-- updated model_downloads and checking for table
SELECT * FROM model_downloads;

SELECT COUNT(*), COUNT(DISTINCT model), MIN(snapshot_date), MAX(snapshot_date)
FROM model_downloads;

-- act 2: choosing one benchmark for the analysis and cross checking which models with highest count were used for the benchmark
SELECT threshold_model, MIN(release_date), MAX(release_date), COUNT(*)
FROM price_at_fixed_performance
WHERE benchmark = 'MMLU'
GROUP BY 1;

-- acts 3: draft
-- what are the total number of downloads per merged modality
SELECT 
    SUM("downloadsAllTime") AS total_downloads, 
    merged_modality
FROM model_downloads
GROUP BY merged_modality
ORDER BY total_downloads DESC;
WITH labeled AS (
    SELECT EXTRACT(YEAR FROM created)::int AS created_year, merged_modality,
           CASE
             WHEN merged_modality LIKE '%Undocumented%'   THEN 'Undocumented'
             WHEN merged_modality LIKE '%Embed/Class%'    THEN 'Embeddings & classification'
             WHEN merged_modality LIKE '%Video%'          THEN 'Video'
             WHEN split_part(merged_modality, ' --> ', 1) LIKE '%+%'
                                                          THEN 'Multimodal'
             WHEN merged_modality LIKE '%Audio%'          THEN 'Audio & speech'
             WHEN merged_modality = 'Text --> Text'       THEN 'Text generation'
             WHEN merged_modality LIKE '%--> Image'       THEN 'Image generation'
             ELSE 'Other combinations'
           END AS task_group,
           "downloadsAllTime" AS downloads
    FROM model_downloads
),
by_year AS (
    SELECT created_year, task_group, merged_modality, SUM(downloads) AS downloads
    FROM labeled
    GROUP BY 1, 2, 3
)
SELECT created_year, task_group, merged_modality, downloads,
       ROUND(100.0 * downloads / SUM(downloads) OVER (PARTITION BY created_year), 1) AS share_pct
FROM by_year
ORDER BY created_year, share_pct DESC;

-- checking if older models were more favoured than newer ones in downloads
SELECT EXTRACT(YEAR FROM created)::int AS yr, 
    COUNT(*), 
    SUM("downloadsAllTime") AS total_downloads
FROM model_downloads 
GROUP BY 1 
ORDER BY 1;

-- Does one model dominate its year?
SELECT EXTRACT(YEAR FROM created)::int AS yr, 
    COUNT(*), 
    ROUND(100.0 * SUM("downloadsAllTime") / SUM("downloadsAllTime"), 1) AS share_pct
FROM model_downloads 
GROUP BY 1 
ORDER BY 1;

-- checking if 'this' model modality deserves its own label by the number of downloads
SELECT model, "downloadsAllTime"
FROM model_downloads
WHERE merged_modality = 'Tabular --> Tabular'
ORDER BY "downloadsAllTime" DESC
LIMIT 10;

-- checking for duplicates  
SELECT benchmark, threshold_model, model_name, 
COUNT(*) 
FROM price_at_fixed_performance 
GROUP BY 1,2,3 
HAVING COUNT(*) > 1;

-- total downloads by their merged modality
SELECT 
    SUM("downloadsAllTime") AS total_downloads, 
    merged_modality
FROM model_downloads
GROUP BY merged_modality;

-- fixed -- what were ais being used for as prices went down
WITH by_year AS (
    SELECT EXTRACT(YEAR FROM created)::int AS created_year,
           merged_modality,
           SUM("downloadsAllTime") AS downloads
    FROM model_downloads
    GROUP BY 1, 2
)
SELECT created_year, merged_modality, downloads,
       ROUND(100.0 * downloads / SUM(downloads) OVER (PARTITION BY created_year), 1) AS share_pct
FROM by_year
ORDER BY created_year, share_pct DESC;

-- checking for duplicates
SELECT *
FROM price_at_fixed_performance
WHERE benchmark = 'MMLU'
  AND threshold_model = 'GPT-3'
  AND BTRIM(model_name) IN ('gpt-3', 'llama_2-7b')
ORDER BY model_name, release_date;

SELECT DISTINCT benchmark, threshold_model 
FROM price_at_fixed_performance