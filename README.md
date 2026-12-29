# LLM Economics & Adoption Dashboard

> **As LLMs got cheaper, who adopted them, and what did they build?**

An interactive data story built with Python, PostgreSQL and Streamlit. It follows three things: how much cheaper it became to reach a fixed level of model performance, how organizational AI adoption changed over the same years, and how the mix of open models people download has shifted.

**Live dashboard:** **(https://llm-economic-dashboard-a3j3fsuqxlomm7w88sy3vz.streamlit.app)**

**Act 1: The price collapse:** 
![Act 1: the price collapse](docs/screenshots/act1_price_collapse.png)

**Act 2: Adoption**
![Act 2: adoption](docs/screenshots/act2_addoption_overlay.png)

**Act 3: What they built**
![Act 3: what they built](docs/screenshots/act3_modality%20shares.png)


---

## Key findings

1. **The price of a fixed level of capability collapsed.** The cheapest known way to reach GPT-3-level performance on MMLU fell from \$60 per 1M tokens (gpt-3, Nov 2021) to \$0.07 (gemini-1.5-flash-8b, Oct 2024), about 860x. For GPT-4-level performance the fall was from \$37.50 (gpt-4-0314, Mar 2023) to \$0.175 (Gemini 2.0 Flash, Feb 2025), about 210x. This is the price of *matching a fixed performance level*, not the price of frontier models.

2. **Adoption rose as prices fell, and the timing depends on the threshold.** Respondents reporting AI use at their organization rose from 55% (2023) to 78% (2024) to 88% (2025); for generative AI, from 33% to 71% to 79%. GPT-3-level prices fell below \$1 in 2023, the year before the jump. GPT-4-level prices fell below \$1 only in February 2025, so the "price first" ordering does not hold for that threshold. Annual data cannot separate price from other causes such as the launch of ChatGPT, and adoption also rose from 20% to 47% in 2018, before modern LLMs.

3. **Open models shifted from components to products.** Among open models created in 2022, 78% of downloads were embeddings and classification models and 11% were text generation. For models created in 2025 the shares are 17% and 56%. Multimodal rose from 0.9% to 10% and video from none to 6.7%. The 2025 group is small (178 models vs 1,014 in 2022), and five Qwen models account for about half of its downloads.

---
## Questions you might have

<details>
<summary><b>Did LLMs really get 860× cheaper?</b></summary>

Not LLMs in general. What fell about 860× is the cheapest known way to *reach a fixed performance level*: GPT-3-level on MMLU cost \$60 per 1M tokens with gpt-3 in Nov 2021 and \$0.07 with gemini-1.5-flash-8b in Oct 2024. Those are different models, which is the point of holding performance fixed. Frontier model prices did not fall this far.
</details>

<details>
<summary><b>Did falling prices cause the jump in adoption?</b></summary>

The data can't say, though the The timing fits: GPT-3-level prices fell below \$1 in 2023, and respondents reporting AI use rose from 55% to 78% in 2024. But ChatGPT launched in late 2022, AI use also jumped in 2018 before modern LLMs, and annual data can't separate these explanations.
</details>

<details>
<summary><b>Doesn't the GPT-4-level result undercut your story?</b></summary>

GPT-4-level prices fell below \$1 only in February 2025, after the 2024 adoption rise, so the "price first" ordering holds only for the GPT-3 threshold. What both thresholds show is that prices fell by orders of magnitude while adoption rose. This is to say GPT-4 level narrowed done the story.
</details>

<details>
<summary><b>Why MMLU?</b></summary>

It has the longest and cleanest price series and is widely used. HumanEval, MATH-500, MATH Level 5 and GPQA Diamond also showed prices falling within each series, but I show only MMLU, because, it is a multiple-choice knowledge test, so it is a proxy for capability, not a complete measure.
</details>

<details>
<summary><b>What does "adoption" measure here?</b></summary>

The share of survey respondents who say their organization uses AI in at least one business function (for generative AI, "regular use"), from McKinsey's surveys as reported by the Stanford AI Index. It is self-reported, so the AI Index calls it directional. It covers AI in general, not LLMs only, and doesn't show which industries or company types adopted.
</details>

<details>
<summary><b>How reliable is the "what they built" chart?</b></summary>

It describes widely downloaded open models, grouped by creation year, using cumulative downloads. The 2025 group is small (178 models vs 1,014 in 2022), and five Qwen models account for about half of its downloads, so read it as a shift in what open-model users download, not all AI use.
</details>

<details>
<summary><b>How do I know the numbers are right?</b></summary>

Each query was compared with an independent pandas calculation, and the mismatches I found are listed under "How I validated the numbers" above, including a snapshot mix-up and a table loaded three times.
</details>

<details>
<summary><b>Why is nothing here about Africa or Nigeria?</b></summary>

I found no nationally representative generative AI adoption survey for Nigeria or most of Africa, so this analysis can't speak to African adoption. That gap is itself a finding.
</details>

---

## Data sources

| What | Source | Used for | License |
|---|---|---|---|
| Lowest price to reach a performance level | Epoch AI [1] | Act 1, Act 2 | [CC BY 4.0]
| Organizational AI adoption | Stanford AI Index 2026, Figure 4.3.1 [2] | Act 2 | CC BY-ND 4.0: Charts by me, Data by AI Index |
| Open-model downloads | Hugging Face dataset `mmpr/open_model_evolution_data` [3, 4] | Act 3 | Not stated on the dataset card |
| Launch events | Hand-built events table, one source URL per event | Act 1 markers | n/a |
| API price list (Aug 2026) | LLM Price History repo [5] | Loaded, not charted | [CC BY 4.0]
| Launch prices 2023 to 2026 | LLMCalculator [6] | Loaded, not charted | CC BY 4.0 |

## References

[1] Cottier, B., et al. (2025). *LLM inference prices have fallen rapidly but unequally across tasks*. Epoch AI. https://epoch.ai/data-insights/llm-inference-price-trends. Accessed 28 Dec 2026.

[2] Sajadieh, S., Fattorini, L., Perrault, R., Gil, Y., Parli, V., et al. (2026). *The AI Index 2026 Annual Report*. AI Index Steering Committee, Institute for Human-Centered AI, Stanford University, Stanford, CA, April 2026. https://hai.stanford.edu/ai-index/2026-ai-index-report. https://doi.org/10.48550/arXiv.2606.15708. Adoption figures (Figure 4.3.1) are drawn from McKinsey & Company's State of AI surveys.

[3] Longpre, S., Akiki, C., Lund, C., Kulkarni, A., Chen, E., Solaiman, I., Ghosh, A., Jernite, Y., & Kaffee, L.-A. (2025). *Economies of Open Intelligence: Tracing Power & Participation in the Model Ecosystem*. arXiv:2512.03073. https://arxiv.org/abs/2512.03073

[4] mmpr. *open_model_evolution_data* [dataset]. Hugging Face. https://huggingface.co/datasets/mmpr/open_model_evolution_data. Companion dataset to [3]. Snapshot used: 21 Dec 2026.

[5] Finest-AI. *llm-price-history* [dataset]. GitHub. https://github.com/Finest-AI/llm-price-history. Prices observed 23 Aug 2026.

[6] LLMCalculator.net (2026). *LLM API Pricing History 2023–2026*. https://llmcalculator.net/llm-pricing-history (CC BY 4.0).

---

## How it works

```
data/raw  ->  pandas cleaning  ->  PostgreSQL (7 tables)  ->  sql/act*.sql  ->  export_queries.py  ->  data/processed/*.csv  ->  Streamlit app
```

- **Cleaning and loading:** `notebooks/llm_datasets.ipynb` reads each raw file, cleans it with pandas and loads it into PostgreSQL.
- **Database tables:** `providers`, `price_records`, `price_at_fixed_performance`, `events`, `adoption_snapshots`, `model_downloads`, `hf_downloads_by_developer`.
- **Analysis queries:** one SQL file per act in `sql/`.
- **Export:** `export_queries.py` runs each `act*.sql` file and writes the result to `data/processed/`.
- **Dashboard:** `app/app.py` reads those CSV files.

**Why the deployed app reads CSVs and not the database:** Streamlit Community Cloud cannot reach a database running on a laptop. The CSVs are the saved outputs of the SQL queries, so the dashboard shows a snapshot, which refreshes when I rerun the export. A hosted database would make it live.

**SQL used:** joins across tables, `GROUP BY` aggregations, window functions (`LAG` with `PARTITION BY` for price changes, `SUM() OVER` for shares of a total), CTEs for multi-step logic, and `CASE` expressions to group 52 modality labels into task groups.

---

## How I validated the numbers

- Each act's SQL output was compared with an independent pandas calculation (row counts, values and share totals). 
- **There was a mismatch that turned out to be two different snapshots.** My SQL modality totals were lower than pandas in all 52 groups. A model-by-model comparison showed that I had reloaded a live dataset on a later date. I saved the snapshot (21 Dec 2026), added a `snapshot_date` column and reloaded. After that, all 1,940 models matched exactly.
- **A load that ran three times.** Comparing `COUNT(*)` with `COUNT(DISTINCT model)` showed 5,820 rows for 1,940 models. I truncated and reloaded the table.
- **Price changes that went up.** A `LAG` without a partition compared prices from different performance thresholds. Partitioning by benchmark and threshold made every change zero or negative.
- **A result that complicated the story.** I tested a second threshold (GPT-4-level) and found the price only crossed \$1 in February 2025. I reported it on the dashboard instead of dropping it.
- **A table I chose not to build.** A suggested "adopter segment and use case" table had no data source, so I left it out.

---

## Limitations

The full list is in the dashboard's "Caveats and methodology" section and in [`docs/methodology.md`](docs/methodology.md). The main ones:

- Annual data shows ordering, not causation.
- Prices are the lowest known price at a performance level, not what typical users pay.
- Adoption counts respondents reporting AI use, not LLM use, and not which industries adopted.
- Act 3 covers open-weight models only, using cumulative downloads grouped by creation year, and the 2025 group is small and concentrated.
- I found no nationally representative generative AI adoption survey for Nigeria or most of Africa, so this story cannot speak to African adoption.

---

## Run it yourself

```bash
git clone https://github.com/desireodion/llm-economic-dashboard
cd data-analysis-projects
python -m venv .venv
.venv\Scripts\activate          # Windows. On macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app/app.py
```

To rebuild the CSVs from the database (optional): install PostgreSQL, copy `.env.example` to `.env` and set `DATABASE_URL`, load the data with `notebooks/llm_datasets.ipynb`, then run `python export_queries.py`.

---

## Project structure

```
app/                 Streamlit app (app.py)
data/raw/            untouched downloads
data/processed/      CSV outputs of the SQL queries (read by the app)
docs/                methodology.md and screenshots/
notebooks/           cleaning, loading and validation notebook
sql/                 one query file per act, plus checks.sql
export_queries.py    runs the act queries and writes the CSVs
requirements.txt
.env.example         shows the variable name, never the real value
```

---

## What changed

- **Oct 2026:** three-act structure added to the original plan (price collapse, who adopted, what they built).
- **Oct 2026:** the AI Index adoption series became the Act 2 backbone. A US adoption tracker was dropped because its series starts in 2024, after most of the price drops. A capability-tier price index was replaced by Epoch AI's fixed-performance prices.
- **Dec 2026:** the downloads dataset turned out to hold snapshots from 2025 onward, not a 2020 to 2025 weekly series, so Act 3 compares models by creation year instead of showing downloads over time.
- **Dec 2026:** SQL results validated against pandas; dashboard built; a GPT-4-level threshold added after finding that the price-first ordering depends on the threshold.

---

## About

Built by **Desire Odion** as a first portfolio project. **www.linkedin.com/in/desire-odion-87b82527b**
