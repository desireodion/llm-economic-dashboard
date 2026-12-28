# setting up streamlit  app
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="LLM Economics & Adoption", layout="centered")

DATA = Path(__file__).resolve().parent.parent / "data" / "processed"

@st.cache_data
def load(name, date_col=None):
    return pd.read_csv(DATA / name, parse_dates=[date_col] if date_col else [])

# title and intro text for the dashboard
st.title("LLM Economics & Adoption")
st.header("As LLMs got cheaper, who adopted them, and what did they build?")
st.write("An interactive data story exploring the collapse of LLM API pricing (2022–2026) "
         "alongside adoption trends from the Stanford AI Index and the Hugging Face ecosystem. "
         "The analysis sought to understand the connection between the collapse of llm prices and their adoption. "
         "and this all to a simple question that encompasses all areas: As LLMs got cheaper, who adopted them, and what did they build?")


with st.container():
    series = load("act1_price_series.csv", "release_date")
    s = (series[(series["benchmark"] == "MMLU") &
                (series["threshold_model"].str.strip() == "GPT-3")]
         .sort_values("release_date"))
    ratio = s.iloc[0]["price"] / s.iloc[-1]["price"]

    ov = load("act2_adoption_overlay.csv")
    ov["adoption_pct"] = ov["response_percentage"] * 100
    price = ov.dropna(subset=["lowest_price"]).drop_duplicates("year")
    below_1 = int(price.loc[price["lowest_price"] < 1, "year"].min())
    ai = ov[ov["label"] == "AI"].set_index("year")["adoption_pct"]
    before, after = ai[below_1], ai[below_1 + 1]

    act3 = load("act3_modality_share.csv").rename(columns={"year": "created_year"})
    pv = (act3[act3["created_year"].isin([2022, 2025])]
          .pivot_table(index="task_group", columns="created_year",
                       values="share_pct", aggfunc="sum").fillna(0))

    c1, c2, c3 = st.columns(3)
    c1.metric("Cost to match GPT-3-level MMLU", f"~{round(ratio, -1):,.0f}× cheaper")
    c2.metric("Respondents report, 2023 to 2024", 
              f"{before:.0f}% to {after:.0f}%")
    tg = "Text generation"
    c3.metric("Text-generation share of downloads", f"{pv.loc[tg, 2022]:.0f}% to {pv.loc[tg, 2025]:.0f}%")


# act 1
st.subheader("Act 1: The price collapse")
st.write("The chart below shows the collapse of LLM prices via a selected model-- GPT-3 and benchmark-- MMLU(Massive Multitask Language Understanding). " \
        "MMLU is a widely used benchmark test as it evaluates models general intelligence through 57 diverse subjects and professional standardized tests. "
        "This analysis was done while also comparing GPT-3 level to GPT-4 level prices through the years. "
        "The chart shows the price per 1M tokens (log scale) over time, "
        "with markers for key events that may have influenced pricing. "
        "The data is sourced from Epoch AI, which tracks the lowest known prices at various benchmark performance levels. "
        "The chart shows that GPT-3 prices started to fall below $1 in 2023 while GPT-4 prices stayed above $1 until February 2025.")

series = load("act1_price_series.csv", "release_date")
s = (series[(series["benchmark"] == "MMLU") &
            (series["threshold_model"].str.strip() == "GPT-3")]
     .sort_values("release_date"))

first, last = s.iloc[0], s.iloc[-1]
ratio = first["price"] / last["price"]

fig = px.line(s, x="release_date", y="price", markers=True, log_y=True,
              hover_data=["model_name"],
              labels={"price": "USD per 1M tokens (log scale)", "release_date": ""})
scale = st.radio("Price axis", ["Log", "Linear"], horizontal=True)
if scale == "Log":
    fig.update_yaxes(type="log", tickvals=[0.05, 0.1, 0.5, 1, 5, 10, 50],
                     ticktext=["$0.05", "$0.10", "$0.50", "$1", "$5", "$10", "$50"])
else:
    fig.update_yaxes(type="linear", tickprefix="$")
fig.update_traces(line_color="#4c9be8")

# events markers
events = load("events.csv", "event_date")
in_range = events["event_date"].between(s["release_date"].min(), s["release_date"].max())
events = events[in_range].sort_values("event_date")  

KEEP = ['E003', 'E008', 'E014', 'E019']       
events = events[events["event_id"].isin(KEEP)]

for _, e in events.head(6).iterrows():
    fig.add_shape(type="line", x0=e["event_date"], x1=e["event_date"],
                  y0=0, y1=1, xref="x", yref="paper",
                  line=dict(dash="dot", width=1, color="gray"))
    fig.add_annotation(x=e["event_date"], y=1, yref="paper", text=e["event_name"],
                       showarrow=False, textangle=-90, yanchor="top")

# endpoints markers
ends = pd.DataFrame([first, last])
fig.add_trace(go.Scatter(
    x=ends["release_date"], y=ends["price"], mode="markers+text",
    text=[f"{r.model_name}: ${r.price:g}" for r in ends.itertuples()],
    textposition=["top right", "bottom left"],
    marker=dict(size=9, color="#ffb454"), showlegend=False))


g4 = (series[(series["benchmark"] == "MMLU") &
             (series["threshold_model"].str.strip().isin(['GPT-4-0314']))]
      .sort_values("release_date"))
ratio4 = g4.iloc[0]["price"] / g4.iloc[-1]["price"]



fig.data[0].name = "GPT-3-level"
fig.data[0].showlegend = True
fig.add_trace(go.Scatter(
    x=g4["release_date"], y=g4["price"], mode="lines+markers",
    name="GPT-4-level", line=dict(color="#7bd88f"), customdata=g4[["model_name"]],
    hovertemplate="%{customdata[0]}<br>$%{y:g} per 1M tokens<extra></extra>"))
fig.update_layout(legend=dict(orientation="h", y=-0.12, x=0),
                  title=f"Matching GPT-3-level MMLU got ~{round(ratio, -1):,.0f}× cheaper; "
                        f"and GPT-4-level ~{round(ratio4, -1):,.0f}×")

st.plotly_chart(fig)
st.caption("Source: Epoch AI (https://epoch.ai/data-insights/llm-inference-price-trends?st_source=ai_overview). This shows the lowest known price at this performance level. "
           "Epoch's data runs to February 2025; the last record low shown is "
           f"{last['release_date']:%b %Y}. "
            "The chart shows two series cover different windows (GPT-3-level: 2021–2024, GPT-4-level: 2023–2025)")


# act 2: who adopted llms when prices fell
st.subheader("Act 2: Who adopted")
st.write("After price dropped there was a pattern, more AI models were being adopted. "
        "The chart below shows the percentage rate at which organisations adopted AI models through the years even when GenAI began to launch. "
        "AI was been adopted even before GenAI began to launch, though GenAI was been adopted at a much higher rate from 2023. "
        "The chart also used the same model and threshold as the first act, "
        "and in this act we can see that the adoption rate of AI rose from 2023 (with the launch of GenAI) to 2024, the year after GPT-3-level prices fell below $1 in 2023.")

ov = load("act2_adoption_overlay.csv")
ov["adoption_pct"] = ov["response_percentage"] * 100

price = ov.dropna(subset=["lowest_price"]).drop_duplicates("year")
below_1 = int(price.loc[price["lowest_price"] < 1, "year"].min())

ai = ov[ov["label"] == "AI"].set_index("year")["adoption_pct"]
before, after = ai[below_1], ai[below_1 + 1]

fig2 = px.line(ov.sort_values("year"), x="year", y="adoption_pct", color="label",
               markers=True,
               color_discrete_map={"AI": "#4c9be8", "GenAI": "#ffb454"},
               title=f"AI adoption rose from {before:.0f}% to {after:.0f}% the year "
                     f"after GPT-3-level prices fell below $1",
               labels={"adoption_pct": "Respondents reporting AI use at their organization (%)", "year": "", "label": ""})
fig2.update_layout(legend=dict(orientation="h", y=-0.12, x=0))

fig2.update_xaxes(dtick=1)
fig2.update_yaxes(range=[0, 100], ticksuffix="%")
fig2.add_vline(x=below_1, line_dash="dot", line_color="gray",
               annotation_text="GPT-3-level price falls below $1",
               annotation_position="top left")


st.plotly_chart(fig2)
st.caption("Sources: Stanford AI Index (adoption): https://aiindex.stanford.edu/ & Epoch AI (price): https://epoch.ai/data-insights/llm-inference-price-trends?st_source=ai_overview. The annual data shows "
           "ordering, not causation: ChatGPT launched in late 2022 and may also have "
           "driven adoption. Generative AI is measured only from 2023. "
            "With a GPT-4-level threshold, the price crosses "
            "$1 only in February 2025, so the ordering is threshold-dependent;"
            " the adoption rise coincides with GPT-4-level prices falling about 17× from launch by May 2024. ")


# act 3: what they buil
st.subheader("Act 3: What they built")
st.write("The chart below shows the share of downloads by task group for open-weight models created in 2022 vs 2025. "
         "The chart shows that models in their respective task groups have different adoption patterns. "
         "The share of downloads for text generation models created in 2025 "
         "is much higher than that for 2022 which rose from 11% to 56%. Other models also had higher rates than they did in 2022. "
         "Having multimodal models going from 0.9% to 10% and video from 0% to 6.7%,  " \
         "though embedding and classification models had lower rates than they did in 2022, dropping from 78% to 17%. "
         "The scope of the chart is based on widely downloaded open models grouped by creation year.")

act3 = load("act3_modality_share.csv").rename(columns={"year": "created_year"})

pv = (act3[act3["created_year"].isin([2022, 2025])]
      .pivot_table(index="task_group", columns="created_year",
                   values="share_pct", aggfunc="sum").fillna(0))
pv = pv[(pv[2022] >= 3) | (pv[2025] >= 3)]          

def spread(vals, gap=4.0, iters=50):
    pos = list(vals)
    for _ in range(iters):
        order = sorted(range(len(pos)), key=lambda i: pos[i])
        for a, b in zip(order, order[1:]):
            d = pos[b] - pos[a]
            if d < gap:
                shift = (gap - d) / 2
                pos[a] -= shift
                pos[b] += shift
    return pos

def fmt(v):
    return f"{v:.0f}%" if v >= 10 else f"{v:.1f}%"

names = list(pv.index)
v22, v25 = list(pv[2022]), list(pv[2025])
y22, y25 = spread(v22), spread(v25)
top22, top25 = pv[2022].idxmax(), pv[2025].idxmax()

fig3 = go.Figure()
for i, name in enumerate(names):
    change = v25[i] - v22[i]
    color = "#4c9be8" if change >= 5 else "#ffb454" if change <= -5 else "#8a8f98"
    fig3.add_trace(go.Scatter(
        x=[2022, 2025], y=[v22[i], v25[i]], mode="lines+markers",
        line=dict(color=color, width=2.5), marker=dict(size=8), showlegend=False,
        hovertemplate=f"{name}<br>%{{y:.1f}}% of downloads<extra></extra>"))
    fig3.add_annotation(x=2022, y=y22[i], text=f"{name} {fmt(v22[i])}", showarrow=False,
                        xanchor="right", xshift=-8, font=dict(size=12, color=color))
    fig3.add_annotation(x=2025, y=y25[i], text=f"{v25[i]:.0f}% {name}", showarrow=False,
                        xanchor="left", xshift=8, font=dict(size=12, color=color))

fig3.update_layout(
    title=dict(text=f"Open models created in 2022 were {pv[2022].max():.0f}% {top22.lower()} by downloads;"
                    f"<br>those created in 2025 are {pv[2025].max():.0f}% {top25.lower()}",
               x=0, font=dict(size=16)),
    margin=dict(l=190, r=190, t=100), height=520)
fig3.update_yaxes(visible=False, range=[-8, 85])
fig3.update_xaxes(tickvals=[2022, 2025], range=[2021.6, 2025.4], showgrid=False)
fig3.update_yaxes(visible=False, range=[-3, 85])
st.plotly_chart(fig3)
st.caption("Source: Hugging Face model downloads (https://huggingface.co/datasets/mmpr/open_model_evolution_data: snapshot 21 Dec 2026), grouped by the year "
           "each model was created. Cumulative downloads of open-weight models only; the 2025 "
           "group has far fewer models (178 vs 1,014 in 2022) and has had less time to "
           "accumulate downloads. A few Qwen models account for roughly half of 2025's text "
           "generation share. Groups under 3% in both years are not shown.")


# caveats and methodology
with st.expander("Caveats and methodology"):
    st.markdown(r"""
**What the data is**
- **Prices (Act 1, 2):** Epoch AI, the lowest known price per 1M tokens at which any model reached a given MMLU performance level (GPT-3-level or GPT-4-level). It runs to February 2025; the last GPT-3-level record low is October 2024.
- **Adoption (Act 2):** Stanford AI Index 2026 (Figure 4.3.1), based on McKinsey's annual State of AI surveys: the share of respondents who report that their organization uses AI in at least one business function (for generative AI, "regularly uses"). Self-reported, which the AI Index describes as directional. Generative AI is measured only from 2023.
- **Downloads (Act 3):** Hugging Face snapshot of 21 Dec 2026, cumulative all-time downloads of open-weight models, grouped by the year each model was created.
- Also collected and loaded into the database but not shown in these charts: the LLM Price History repo (API prices) and LLMCalculator launch prices.

**Method choices**
- MMLU is used because it has the longest, cleanest series. HumanEval, MATH-500, MATH Level 5 and GPQA Diamond also showed prices falling within each series; they are not shown.
- "Below \$1" is a convenient cutoff, not a threshold with special meaning.
- Task groups come from the dataset's `merged_modality` field using simple rules, so a model that takes text and produces video falls under Video. Groups under 3% in both years are hidden, and Undocumented is kept separate.

**What it can't show**
- **Causation:** Annual data shows ordering only. ChatGPT launched in late 2022, and AI adoption also rose from 20% to 47% in 2018, before modern LLMs.
- **The ordering depends on the threshold:** GPT-3-level prices fell below \$1 in 2023, but GPT-4-level prices did so only in February 2025, after the 2024 adoption rise.
- **Who adopted:** The data counts organizations using AI in general, not LLMs specifically, and not which industries or company types.
- **What users pay:** Epoch gives the lowest known price at a performance level, not typical or frontier prices.
- **Benchmarks:** These are a proxy for capability, and MMLU is a multiple-choice knowledge test.
- **Act 3 is a small, concentrated sample:** The 2025 group has 178 models against 1,014 in 2022 and has had less time to accumulate downloads. Five Qwen models account for about half of the 2025 downloads.
- **Different populations:** Prices describe API models, and downloads describe open-weight models. Closed models are not on Hugging Face, and the two are not joined.
- **Geography:** I found no nationally representative generative AI adoption survey for Nigeria or most of Africa, so this story cannot speak to African adoption.
""")









