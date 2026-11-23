-- Standardizing mixed casing to avoid errors when merging tables
UPDATE pricing_cal
SET provider = LOWER(provider)
WHERE LOWER(provider) IN ('mistral', 'google', 'meta', 'anthropic', 'openai', 'deepseek')

-- changing column type
ALTER TABLE price_at_fixed_performance
    ALTER COLUMN release_date TYPE DATE USING release_date::date;

ALTER TABLE events
    ALTER COLUMN event_date TYPE DATE USING event_date::date;