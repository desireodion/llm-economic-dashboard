-- finding adoption trend over the years via fixed price
WITH yearly AS (
    SELECT 
    EXTRACT(YEAR FROM release_date::date) AS date,  
    usd_1m_tokens
    FROM price_at_fixed_performance
)
SELECT 
    y.date, 
    a.response_percentage, 
    y.usd_1m_tokens
FROM yearly y
JOIN adoption_snapshots a 
ON y.date = a.year
GROUP BY 
    y.date, 
    a.response_percentage, 
    y.usd_1m_tokens;

-- finding adoption trend for each benchmark & label over the years via fixed price
WITH yearly_price AS (
    SELECT EXTRACT(YEAR FROM release_date)::int AS year,
           MIN(usd_1m_tokens) AS lowest_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MMLU'        
    GROUP BY 1
)
SELECT a.year, a.label, a.response_percentage, y.lowest_price
FROM adoption_snapshots a
LEFT JOIN yearly_price y ON y.year = a.year
ORDER BY a.label, a.year;

WITH yearly_price AS (
    SELECT EXTRACT(YEAR FROM release_date)::int AS year,
           MIN(usd_1m_tokens) AS lowest_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MATH_5'        
    GROUP BY 1
)
SELECT a.year, a.label, a.response_percentage, y.lowest_price
FROM adoption_snapshots a
LEFT JOIN yearly_price y ON y.year = a.year
ORDER BY a.label, a.year;

WITH yearly_price AS (
    SELECT EXTRACT(YEAR FROM release_date)::int AS year,
           MIN(usd_1m_tokens) AS lowest_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MATH-500'    
    GROUP BY 1
)
SELECT a.year, a.label, a.response_percentage, y.lowest_price
FROM adoption_snapshots a
LEFT JOIN yearly_price y ON y.year = a.year
ORDER BY a.label, a.year;

WITH yearly_price AS (
    SELECT EXTRACT(YEAR FROM release_date)::int AS year,
           MIN(usd_1m_tokens) AS lowest_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'HumanEval'       
    GROUP BY 1
)
SELECT a.year, a.label, a.response_percentage, y.lowest_price
FROM adoption_snapshots a
LEFT JOIN yearly_price y ON y.year = a.year
ORDER BY a.label, a.year;

WITH yearly_price AS (
    SELECT EXTRACT(YEAR FROM release_date)::int AS year,
           MIN(usd_1m_tokens) AS lowest_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'GPQA_Diamond'      
    GROUP BY 1
)
SELECT a.year, a.label, a.response_percentage, y.lowest_price
FROM adoption_snapshots a
LEFT JOIN yearly_price y ON y.year = a.year
ORDER BY a.label, a.year;

-- the lowest prices of each model
SELECT 
    p.model_name, 
    p.observed_date,
    LAG(input_price_per_1m + output_price_per_1m) 
    OVER (PARTITION BY model_name ORDER BY observed_date) AS prev_price
FROM price_records p

-- running total of shares per quarter 
-- revised new
SELECT quarter, SUM("download_shares") AS shares 
FROM hf_downloads_by_developer 
GROUP BY 1 
ORDER BY 1

-- what is the cheapest model per tier 
WITH cheapest AS (
    SELECT r.tier, p.release_date, p.model_name, (r.input_price_per_1m + r.output_price_per_1m) AS price,
           ROW_NUMBER() OVER (PARTITION BY tier, release_date
                              ORDER BY (r.input_price_per_1m + r.output_price_per_1m)) AS rn
    FROM price_at_fixed_performance p                                  
    JOIN (SELECT DISTINCT model_name, tier, input_price_per_1m, output_price_per_1m FROM price_records) r
    ON p.model_name = r.model_name
),
indexed AS (
    SELECT tier, release_date, model_name, price,
           LAG(price) OVER (PARTITION BY tier ORDER BY release_date) AS prev_price
    FROM cheapest
    WHERE rn = 1                                            
)
SELECT tier, release_date, model_name, price, prev_price,
       ROUND(100.0 * (price - prev_price) / prev_price, 1) AS pct_change
FROM indexed
ORDER BY tier, release_date;

-- what is the % of price change for each benchmark & threshold_model over time
WITH series AS (
    SELECT release_date, threshold_model, model_name, usd_1m_tokens AS price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MMLU'
),
stepped AS (
    SELECT *, LAG(price) OVER (ORDER BY release_date) AS prev_price
    FROM series
)
SELECT release_date, threshold_model, model_name, price, prev_price,
       ROUND(100.0 * ((price - prev_price) / prev_price)::NUMERIC, 1) AS pct_change
FROM stepped
ORDER BY release_date;

WITH series AS (
    SELECT release_date, threshold_model, model_name, usd_1m_tokens AS price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MATH-500'
),
stepped AS (
    SELECT *, LAG(price) OVER (ORDER BY release_date) AS prev_price
    FROM series
)
SELECT release_date, threshold_model, model_name, price, prev_price,
       ROUND(100.0 * ((price - prev_price) / prev_price)::NUMERIC, 1) AS pct_change
FROM stepped
ORDER BY release_date;

WITH series AS (
    SELECT release_date, threshold_model, model_name, usd_1m_tokens AS price
    FROM price_at_fixed_performance
    WHERE benchmark = 'HumanEval'
),
stepped AS (
    SELECT *, LAG(price) OVER (ORDER BY release_date) AS prev_price
    FROM series
)
SELECT release_date, threshold_model, model_name, price, prev_price,
       ROUND(100.0 * ((price - prev_price) / prev_price)::NUMERIC, 1) AS pct_change
FROM stepped
ORDER BY release_date;

WITH series AS (
    SELECT release_date, threshold_model, model_name, usd_1m_tokens AS price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MATH_5'
),
stepped AS (
    SELECT *, LAG(price) OVER (ORDER BY release_date) AS prev_price
    FROM series
)
SELECT release_date, threshold_model, model_name, price, prev_price,
       ROUND(100.0 * ((price - prev_price) / prev_price)::NUMERIC, 1) AS pct_change
FROM stepped
ORDER BY release_date;

WITH series AS (
    SELECT release_date, threshold_model, model_name, usd_1m_tokens AS price
    FROM price_at_fixed_performance
    WHERE benchmark = 'GPQA_Diamond'
),
stepped AS (
    SELECT *, LAG(price) OVER (ORDER BY release_date) AS prev_price
    FROM series
)
SELECT release_date, threshold_model, model_name, price, prev_price, 
       ROUND(100.0 * ((price - prev_price) / prev_price)::NUMERIC, 1) AS pct_change
FROM stepped
ORDER BY release_date;

-- low price at fixed performance per benchmark
WITH stepped AS (
    SELECT benchmark, threshold_model, release_date, model_name,
           benchmark_score,
           usd_1m_tokens::numeric AS price,
           LAG(usd_1m_tokens::numeric) OVER (
               PARTITION BY benchmark, threshold_model
               ORDER BY release_date, model_name
           ) AS prev_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MATH_5'
)
SELECT benchmark, threshold_model, release_date, model_name, benchmark_score,
       price, prev_price,
       ROUND(100.0 * (price - prev_price) / NULLIF(prev_price, 0), 1) AS pct_change
FROM stepped
ORDER BY benchmark, threshold_model, release_date, model_name;

WITH stepped AS (
    SELECT benchmark, threshold_model, release_date, model_name,
           benchmark_score,
           usd_1m_tokens::numeric AS price,
           LAG(usd_1m_tokens::numeric) OVER (
               PARTITION BY benchmark, threshold_model
               ORDER BY release_date, model_name
           ) AS prev_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MATH-500'
)
SELECT benchmark, threshold_model, release_date, model_name, benchmark_score,
       price, prev_price,
       ROUND(100.0 * (price - prev_price) / NULLIF(prev_price, 0), 1) AS pct_change
FROM stepped
ORDER BY benchmark, threshold_model, release_date, model_name;

WITH stepped AS (
    SELECT benchmark, threshold_model, release_date, model_name,
           benchmark_score,
           usd_1m_tokens::numeric AS price,
           LAG(usd_1m_tokens::numeric) OVER (
               PARTITION BY benchmark, threshold_model
               ORDER BY release_date, model_name
           ) AS prev_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'HumanEval'
)
SELECT benchmark, threshold_model, release_date, model_name, benchmark_score,
       price, prev_price,
       ROUND(100.0 * (price - prev_price) / NULLIF(prev_price, 0), 1) AS pct_change
FROM stepped
ORDER BY benchmark, threshold_model, release_date, model_name;

WITH stepped AS (
    SELECT benchmark, threshold_model, release_date, model_name,
           benchmark_score,
           usd_1m_tokens::numeric AS price,
           LAG(usd_1m_tokens::numeric) OVER (
               PARTITION BY benchmark, threshold_model
               ORDER BY release_date, model_name
           ) AS prev_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'GPQA_Diamond'
)
SELECT benchmark, threshold_model, release_date, model_name, benchmark_score,
       price, prev_price,
       ROUND(100.0 * (price - prev_price) / NULLIF(prev_price, 0), 1) AS pct_change
FROM stepped
ORDER BY benchmark, threshold_model, release_date, model_name;

WITH stepped AS (
    SELECT benchmark, threshold_model, release_date, model_name,
           benchmark_score,
           usd_1m_tokens::numeric AS price,
           LAG(usd_1m_tokens::numeric) OVER (
               PARTITION BY benchmark, threshold_model
               ORDER BY release_date, model_name
           ) AS prev_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'LMSys_Chatbot_Arena_ELO'
)
SELECT benchmark, threshold_model, release_date, model_name, benchmark_score,
       price, prev_price,
       ROUND(100.0 * (price - prev_price) / NULLIF(prev_price, 0), 1) AS pct_change
FROM stepped
ORDER BY benchmark, threshold_model, release_date, model_name;

-- average input price per year
SELECT 
    model_name, tier,
    ROUND(AVG(input_price_per_1m),2) as average, 
    EXTRACT(YEAR FROM observed_date) AS year
FROM price_records
GROUP BY 1,2,4
ORDER BY 3 ASC;

-- what is the cheapest model per tier
WITH cheapest AS (
    SELECT r.tier, p.release_date, p.model_name, (r.input_price_per_1m + r.output_price_per_1m) AS price,
           ROW_NUMBER() OVER (PARTITION BY tier, release_date
                              ORDER BY (r.input_price_per_1m + r.output_price_per_1m)) AS rn        
    JOIN (SELECT DISTINCT model_name, tier, input_price_per_1m, output_price_per_1m FROM price_records) r
    ON p.model_name = r.model_name
),
indexed AS (
    SELECT tier, release_date, model_name, price,
           LAG(price) OVER (PARTITION BY tier ORDER BY release_date) AS prev_price
    FROM cheapest
    WHERE rn = 1                                            
)
SELECT tier, release_date, model_name, price, prev_price,
       ROUND(100.0 * (price - prev_price) / prev_price, 1) AS pct_change
FROM indexed
ORDER BY tier, release_date;

-- what is the benchmark score & blended price per quarter for each benchmark
SELECT 
    DATE_TRUNC('quarter', p.release_date) AS timeline_quarter,
    p.model_name,
    p.benchmark_score,
    (r.input_price_per_1m * 0.75) +(r.output_price_per_1m * 0.25) AS blended_cost
FROM price_at_fixed_performance p
JOIN price_records r
ON p.model_name = r.model_name
WHERE p.benchmark = 'MMLU'

SELECT 
    DATE_TRUNC('quarter', p.release_date) AS timeline_quarter,
    p.model_name,
    p.benchmark_score,
    (r.input_price_per_1m * 0.75) +(r.output_price_per_1m * 0.25) AS blended_cost
FROM price_at_fixed_performance p
JOIN price_records r
ON p.model_name = r.model_name
WHERE p.benchmark = 'MATH-500'

SELECT 
    DATE_TRUNC('quarter', p.release_date) AS timeline_quarter,
    p.model_name,
    p.benchmark_score,
    (r.input_price_per_1m * 0.75) +(r.output_price_per_1m * 0.25) AS blended_cost
FROM price_at_fixed_performance p
JOIN price_records r
ON p.model_name = r.model_name
WHERE p.benchmark = 'LMSys_Chatbot_Arena_ELO'

SELECT 
    DATE_TRUNC('quarter', p.release_date) AS timeline_quarter,
    p.model_name,
    p.benchmark_score,
    (r.input_price_per_1m * 0.75) +(r.output_price_per_1m * 0.25) AS blended_cost
FROM price_at_fixed_performance p
JOIN price_records r
ON p.model_name = r.model_name
WHERE p.benchmark = 'HumanEval'

SELECT 
    DATE_TRUNC('quarter', p.release_date) AS timeline_quarter,
    p.model_name,
    p.benchmark_score,
    (r.input_price_per_1m * 0.75) +(r.output_price_per_1m * 0.25) AS blended_cost
FROM price_at_fixed_performance p
JOIN price_records r
ON p.model_name = r.model_name
WHERE p.benchmark = 'MATH_5'