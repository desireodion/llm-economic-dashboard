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
    y.usd_1m_tokens