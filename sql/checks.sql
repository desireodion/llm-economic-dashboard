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