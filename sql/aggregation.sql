-- average input price per year
SELECT 
    ROUND(AVG(input_price_per_1m),2) as average, 
    EXTRACT(YEAR FROM observed_date) AS year
FROM price_records
GROUP BY 2
ORDER BY 2 ASC;

-- total downloads per downloads per quarter
SELECT 
    developer,
    quarter,
    SUM(downloads) AS total_downloads
FROM hf_downloads_by_developer
GROUP BY 1,2
ORDER BY 1
