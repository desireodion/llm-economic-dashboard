-- Act 2: adoption (AI Index) with the lowest price at a fixed performance level
WITH yearly_price AS (
    SELECT EXTRACT(YEAR FROM release_date)::int AS year,
           MIN(usd_1m_tokens) AS lowest_price
    FROM price_at_fixed_performance
    WHERE benchmark = 'MMLU'
      AND threshold_model = 'GPT-3'      
    GROUP BY 1
)
SELECT a.year, a.label, a.response_percentage, y.lowest_price
FROM adoption_snapshots a
LEFT JOIN yearly_price y ON y.year = a.year
ORDER BY a.label, a.year;

SELECT threshold_model, MIN(release_date), MAX(release_date), COUNT(*)
FROM price_at_fixed_performance
WHERE benchmark = 'MMLU'
GROUP BY 1;