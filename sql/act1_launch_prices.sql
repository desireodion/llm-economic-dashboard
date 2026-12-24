-- Act 1 (supporting): launch prices over time
SELECT p.provider_name, r.model_name, r.observed_date,
       r.input_price_per_1m, r.output_price_per_1m
FROM price_records r
JOIN providers p ON p.provider_id = r.provider_id
WHERE r.source = 'llmcalculator_launch'
ORDER BY r.observed_date, p.provider_name;