-- Acts 1: record-low price at a fixed performance level, with % change at each step
WITH stepped AS (
    SELECT benchmark, threshold_model, release_date, model_name,
           benchmark_score,
           usd_1m_tokens::numeric AS price,
           LAG(usd_1m_tokens::numeric) OVER (
               PARTITION BY benchmark, threshold_model
               ORDER BY release_date, model_name
           ) AS prev_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MMLU'
)
SELECT benchmark, threshold_model, release_date, model_name, benchmark_score,
       price, prev_price,
       ROUND(100.0 * (price - prev_price) / NULLIF(prev_price, 0), 1) AS pct_change
FROM stepped
ORDER BY benchmark, threshold_model, release_date, model_name;

