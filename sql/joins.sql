-- what the input and output pricing rates for models over the years?
SELECT 
    p.provider_id, 
    p.provider_name, 
    r.model_name, 
    r.input_price_per_1m, 
    r.output_price_per_1m
FROM providers p
JOIN price_records r
ON 
    p.provider_id = r.provider_id
GROUP BY 1,2,3,4,5

