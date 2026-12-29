# setting up streamlit  app
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import textwrap

st.set_page_config(page_title="LLM Economics & Adoption", layout="centered")

DATA = Path(__file__).resolve().parent.parent / "data" / "processed"


@st.cache_data
def load(name, date_col=None):
    return pd.read_csv(DATA / name, parse_dates=[date_col] if date_col else [])


# title and intro text for the dashboard
st.title("LLM Economics & Adoption")
st.header("As LLMs got cheaper, who adopted them, and what did they build?")
st.write("An interactive data story about how much cheaper it became to reach a fixed level "
         "of language-model performance (2021–2025), how organizational AI adoption changed "
         "over the same years, and what kinds of open models people download. It combines price "
         "data from Epoch AI, adoption data from the Stanford AI Index, and download data from "
         "Hugging Face. This all began with a simple question: **As LLMs got cheaper, who adopted them, and "
         "what did they build?**")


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

    act3 = load("act3_modality_share.csv").rename(
        columns={"year": "created_year"})
    pv = (act3[act3["created_year"].isin([2022, 2025])]
          .pivot_table(index="task_group", columns="created_year",
                       values="share_pct", aggfunc="sum").fillna(0))

def kpi_card(label, value):
    return (f'<div style="flex:1 1 180px;border:1px solid rgba(128,128,128,.35);'
            f'border-radius:10px;padding:12px 14px;">'
            f'<div style="font-size:0.8rem;opacity:.75;">{label}</div>'
            f'<div style="font-size:1.6rem;font-weight:700;line-height:1.2;">{value}</div></div>')

tg = "Text generation"
cards = "".join([
    kpi_card("Cost to match GPT-3-level MMLU", f"~{round(ratio, -1):,.0f}× cheaper"),
    kpi_card("Respondents reporting AI use, 2023 to 2024", f"{before:.0f}% to {after:.0f}%"),
    kpi_card("Text-generation share of downloads, 2022 to 2025 models",
             f"{pv.loc[tg, 2022]:.0f}% to {pv.loc[tg, 2025]:.0f}%"),
])
st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:10px;">{cards}</div>',
            unsafe_allow_html=True)

# act 1
st.subheader("Act 1: The price collapse")
st.write(r"""The chart shows the lowest known price, per 1M tokens, at which any model reached a fixed level of performance on MMLU, a widely used multiple-choice test of general knowledge across 57 subjects. The two lines are two performance levels: matching GPT-3 and matching GPT-4 (the original March 2023 version). The price axis is a log scale, so equal vertical steps mean equal percentage drops, and dotted lines mark key events.

Reaching GPT-3-level performance got about 860× cheaper between November 2021 and October 2024, and GPT-4-level about 210× cheaper between March 2023 and February 2025. GPT-3-level prices crossed \$1 in 2023, while GPT-4-level prices stayed above \$1 until February 2025.""")

series = load("act1_price_series.csv", "release_date")
s = (series[(series["benchmark"] == "MMLU") &
            (series["threshold_model"].str.strip() == "GPT-3")].sort_values("release_date"))
g4 = (series[(series["benchmark"] == "MMLU") &
             (series["threshold_model"].str.strip() == "GPT-4-0314")].sort_values("release_date"))

first, last = s.iloc[0], s.iloc[-1]
ratio = first["price"] / last["price"]
ratio4 = g4.iloc[0]["price"] / g4.iloc[-1]["price"]

st.markdown(f"**Matching GPT-3-level MMLU got ~{round(ratio, -1):,.0f}× cheaper; "
            f"GPT-4-level, ~{round(ratio4, -1):,.0f}×**")
scale = st.radio("Price axis", ["Log", "Linear"], horizontal=True)

hover = "%{customdata[0]}<br>$%{y:g} per 1M tokens<extra></extra>"
fig = go.Figure()
fig.add_trace(go.Scatter(x=s["release_date"], y=s["price"], mode="lines+markers",
                         name="GPT-3-level", line=dict(color="#4c9be8"),
                         customdata=s[["model_name"]], hovertemplate=hover))
fig.add_trace(go.Scatter(x=g4["release_date"], y=g4["price"], mode="lines+markers",
                         name="GPT-4-level", line=dict(color="#7bd88f"),
                         customdata=g4[["model_name"]], hovertemplate=hover))

# endpoint price labels
ends = pd.DataFrame([first, last])
fig.add_trace(go.Scatter(x=ends["release_date"], y=ends["price"], mode="markers+text",
                         text=[f"${p:g}" for p in ends["price"]],
                         textposition=["top right", "bottom left"],
                         marker=dict(size=9, color="#ffb454"),
                         showlegend=False, hoverinfo="skip"))

# event markers
events = load("events.csv", "event_date")
in_range = events["event_date"].between(s["release_date"].min(), s["release_date"].max())
events = events[in_range & events["event_id"].isin(['E003', 'E008', 'E014', 'E019'])]
for _, e in events.sort_values("event_date").iterrows():
    fig.add_shape(type="line", x0=e["event_date"], x1=e["event_date"], y0=0, y1=1,
                  xref="x", yref="paper", line=dict(dash="dot", width=1, color="gray"))
    fig.add_annotation(x=e["event_date"], y=1, yref="paper", text=e["event_name"],
                       showarrow=False, textangle=-90, yanchor="top",
                       font=dict(size=10))

if scale == "Log":
    fig.update_yaxes(type="log", tickvals=[0.05, 0.1, 0.5, 1, 5, 10, 50],
                     ticktext=["$0.05", "$0.10", "$0.50", "$1", "$5", "$10", "$50"])
else:
    fig.update_yaxes(type="linear", tickprefix="$")
fig.update_yaxes(title_text="USD per 1M tokens", automargin=True)
fig.update_xaxes(nticks=5, tickformat="%b %Y")
fig.update_layout(legend=dict(orientation="h", y=-0.2, x=0),
                  margin=dict(l=10, r=10, t=20, b=70), height=450, dragmode=False)
st.plotly_chart(fig, config={"displayModeBar": False})
st.caption("Source: Epoch AI (https://epoch.ai/data-insights/llm-inference-price-trends). "
           "Lowest known price at each performance level. Epoch's data runs to February 2025; "
           f"the last GPT-3-level record low shown is {last['release_date']:%b %Y}. "
           "The two series cover different windows (GPT-3-level: 2021–2024, GPT-4-level: 2023–2025).")


# act 2: who adopted llms when prices fell
st.subheader("Act 2: Who adopted")
st.write(r"""The blue line is the share of survey respondents who say their organization uses AI in at least one business function. The amber line, measured from 2023, is regular use of generative AI. The dotted line marks 2023, the year GPT-3-level prices fell below \$1 per 1M tokens.

AI use rose from 55% in 2023 to 78% in 2024 and 88% in 2025, and generative AI from 33% to 71% to 79%. This shows timing, not proof of cause. ChatGPT launched in late 2022, AI use also jumped in 2018 before modern LLMs, and the ordering holds only for the GPT-3 threshold, since GPT-4-level prices fell below \$1 only in 2025.""")

ov = load("act2_adoption_overlay.csv")
ov["adoption_pct"] = ov["response_percentage"] * 100

price = ov.dropna(subset=["lowest_price"]).drop_duplicates("year")
below_1 = int(price.loc[price["lowest_price"] < 1, "year"].min())

ai = ov[ov["label"] == "AI"].set_index("year")["adoption_pct"]
before, after = ai[below_1], ai[below_1 + 1]

st.markdown(rf"**AI use rose from {before:.0f}% to {after:.0f}% the year after "
            rf"GPT-3-level prices fell below \$1**")
st.caption("Share of survey respondents reporting AI use at their organization")

fig2 = px.line(ov.sort_values("year"), x="year", y="adoption_pct", color="label",
               markers=True, color_discrete_map={"AI": "#4c9be8", "GenAI": "#ffb454"},
               labels={"adoption_pct": "", "year": "", "label": ""})
fig2.update_layout(legend=dict(orientation="h", y=-0.15, x=0),
                   margin=dict(l=10, r=10, t=30, b=60), height=400, dragmode=False)
fig2.update_xaxes(dtick=1)
fig2.update_yaxes(range=[0, 100], ticksuffix="%", automargin=True)
fig2.add_vline(x=below_1, line_dash="dot", line_color="gray",
               annotation_text="GPT-3-level price below $1",
               annotation_position="top left", annotation_font_size=11)
st.plotly_chart(fig2, config={"displayModeBar": False})

st.caption("Sources: Stanford AI Index (adoption): https://aiindex.stanford.edu/ & Epoch AI (price): https://epoch.ai/data-insights/llm-inference-price-trends?st_source=ai_overview. The annual data shows "
           "ordering, not causation: ChatGPT launched in late 2022 and may also have "
           "driven adoption. Generative AI is measured only from 2023. "
           "With a GPT-4-level threshold, the price crosses "
           "$1 only in February 2025, so the ordering is threshold-dependent;"
           " the adoption rise coincides with GPT-4-level prices falling about 17× from launch by May 2024. ")


# act 3: what they buil
st.subheader("Act 3: What they built")
st.write("""The chart compares open models by the year they were created, 2022 vs 2025, and shows the share of each group's downloads going to each type of task. Embeddings and classification models fell from 78% to 17% of downloads, while text generation rose from 11% to 56%. Multimodal models rose from 0.9% to 10%, and video models from none to 6.7%.
 
 This is more of a shift among widely downloaded open models, not all AI use. Downloads are the cumulative percentage and the 2025 task group is much smaller (178 models vs 1,014) as newer models had less time to accumulate downloads, and also five Qwen models account for about half of its downloads.""")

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

def wrap(name, width=12):
    return "<br>".join(textwrap.wrap(name, width))

names = list(pv.index)
v22, v25 = list(pv[2022]), list(pv[2025])
y22, y25 = spread(v22, gap=7), spread(v25, gap=7)
top22, top25 = pv[2022].idxmax(), pv[2025].idxmax()

st.markdown(f"**Open models created in 2022 were {pv[2022].max():.0f}% {top22.lower()} "
            f"by downloads; those created in 2025 are {pv[2025].max():.0f}% {top25.lower()}**")

fig3 = go.Figure()
for i, name in enumerate(names):
    change = v25[i] - v22[i]
    color = "#4c9be8" if change >= 5 else "#ffb454" if change <= -5 else "#8a8f98"
    fig3.add_trace(go.Scatter(
        x=[2022, 2025], y=[v22[i], v25[i]], mode="lines+markers",
        line=dict(color=color, width=2.5), marker=dict(size=8), showlegend=False,
        hovertemplate=f"{name}<br>%{{y:.1f}}% of downloads<extra></extra>"))
    fig3.add_annotation(x=2022, y=y22[i], text=f"{wrap(name)} {fmt(v22[i])}",
                        showarrow=False, xanchor="right", xshift=-6, align="right",
                        font=dict(size=11, color=color))
    fig3.add_annotation(x=2025, y=y25[i], text=f"{fmt(v25[i])} {wrap(name)}",
                        showarrow=False, xanchor="left", xshift=6, align="left",
                        font=dict(size=11, color=color))

fig3.update_layout(margin=dict(l=100, r=100, t=20, b=40), height=520, dragmode=False)
fig3.update_yaxes(visible=False, range=[-8, 90])
fig3.update_xaxes(tickvals=[2022, 2025], range=[2021.5, 2025.5], showgrid=False)
st.plotly_chart(fig3, config={"displayModeBar": False})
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
