# LLM Economics & Adoption Dashboard

**As LLMs got dramatically cheaper, who adopted them and what did they build?**

An interactive data story exploring the collapse of LLM API pricing (2023–2026) alongside
adoption trends from the Stanford AI Index and the Hugging Face ecosystem.

**Live dashboard:** [streamlit link here]
 **Built with:** Python · pandas · PostgreSQL ·  Streamlit

---

## Key Findings

1. **GPT-class intelligence got ~100× cheaper in 3 years** — input token prices for
frontier models fell from $30/1M tokens (GPT-4, 2023) to under $0.30 (2026).
2. **Adoption followed price, not capability** — organizational adoption (Stanford HAI)
accelerated fastest in the two years after the first sub-$1/1M-token model launched.
3. **Open-source downloads exploded once cheap capable models existed** — Hugging Face
download shares for open-weight models grew from X% (2023) to Y% (2025).

*Each finding is backed by a chart in the dashboard and a SQL query in `/sql`.*

## Data Sources

| Source | Used for | Link |
| --- | --- | --- |
| LLM Price History (GitHub) | API pricing over time | https://github.com/Finest-AI/llm-price-history |
| LLMCalculator price timeline | Early 2023–2024 price history (CC BY 4.0) | https://llmcalculator.net/llm-pricing-history |
| Stanford HAI AI Index 2026 | Adoption %, investment, download shares | https://hai.stanford.edu/ai-index/2026-ai-index-report |
| Hugging Face Hub API | Model metadata, downloads, release dates | https://huggingface.co/docs/hub/en/api |
| Weekly download time series| Data Provenance Initiative / Economies of Open Intelligence| https://arxiv.org/abs/2512.03073 (dataset linked from paper & HF Space)|

## Methodology & Caveats

- The price-history repo is young; deep 2023–2024 history comes from LLMCalculator.
- HF API returns *cumulative current* downloads, not a time series. Time dimension comes
from `createdAt` and AI Index quarterly download shares.
- AI Index figures are annual snapshots — good for headline trends, not monthly granularity.

## Pipeline

```javascript
HF Hub API / price repo / AI Index  →  pandas cleaning  →  PostgreSQL  →  SQL analysis  →  Streamlit + Plotly
     data/raw/                          notebooks/           4 tables         sql/               app/
```

## Repo Structure

```javascript
├── data/raw/          # untouched downloads
├── data/processed/    # cleaned outputs
├── sql/               # analysis queries (joins, window functions, CTEs)
├── notebooks/         # exploration & validation
└── app/               # Streamlit dashboard
```

## How to Run

```bash
pip install -r requirements.txt
# set DATABASE_URL in .env
python scripts/load_data.py
streamlit run app/main.py
```

## What changed

- **2026-10-XX** — initial release: pricing + adoption story, hero chart with launch annotations