-- building schema
CREATE TABLE providers (
    provider_id   SERIAL PRIMARY KEY,
    provider_name TEXT NOT NULL UNIQUE
);

CREATE TABLE price_records (
    price_id            SERIAL PRIMARY KEY,
    provider_id         INTEGER REFERENCES providers(provider_id),
    model_name          TEXT NOT NULL,
    tier                TEXT NOT NULL,
    observed_date       DATE NOT NULL,
    input_price_per_1m  NUMERIC(10,4),
    output_price_per_1m NUMERIC(10,4),
    source              TEXT NOT NULL,
    source_url          TEXT
);

-- populating tables with data
INSERT INTO providers (provider_name)
SELECT DISTINCT provider FROM price_history
UNION
SELECT DISTINCT provider FROM pricing_cal;

INSERT INTO price_records
  (provider_id, model_name, tier, observed_date, input_price_per_1m,
   output_price_per_1m, source, source_url)
SELECT p.provider_id, h.model, h.tier, h.observed_date, h.input_price,
       h.output_price, 'pricing_history', h.source_url
FROM price_history h
JOIN providers p ON p.provider_name = h.provider
UNION ALL
SELECT p.provider_id, c.model, 'standard', c.launch_date, c.launch_input,
       c.launch_output, 'llmcalculator_launch',
       'https://llmcalculator.net/llm-pricing-history'
FROM pricing_cal c
JOIN providers p ON p.provider_name = c.provider;


