# Methodology

## Purpose

This project measures the relationship between falling LLM API prices and model adoption.
It combines model pricing, Hugging Face ecosystem activity, and organizational adoption
data into a single analytical dashboard.

## Data layers

- `data/raw/`: source downloads and provider model metadata that are not meant to be modified.
- `data/processed/`: cleaned, analysis-ready CSV files used by the dashboard.
- `sql/`: schema, extraction, transformation, and validation queries.
- `notebooks/`: exploratory and validation work.
- `app/`: Streamlit presentation layer.

## Interpretation caveats

- Hugging Face API totals are cumulative counts, not point-in-time download histories.
- Annual AI Index snapshots do not support monthly or quarterly interpretation.
- Price observations may differ in model tier, benchmark, and date coverage.
- Analysis results should be linked to the source and methodology for each chart.
