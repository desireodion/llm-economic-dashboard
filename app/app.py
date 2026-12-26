# setting up streamlit  app
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="LLM Economics & Adoption", layout="centered")

DATA = Path(__file__).resolve().parent.parent / "data" / "processed"

@st.cache_data
def load(name, date_col):
    return pd.read_csv(DATA / name, parse_dates=[date_col])

# title and intro text for the dashboard
st.title("As LLMs got cheaper, who adopted them, and what did they build?")
st.write("Short intro: what this dashboard shows and where the data comes from.")

# act 1
st.header("Act 1: The price collapse")
series = load("act1_price_series.csv", "release_date")
s = (series[(series["benchmark"] == "MMLU") &
            (series["threshold_model"].str.strip() == "GPT-3")]
     .sort_values("release_date"))

first, last = s.iloc[0], s.iloc[-1]
ratio = first["price"] / last["price"]

fig = px.line(s, x="release_date", y="price", markers=True, log_y=True,
              hover_data=["model_name"],
              title=f"Reaching GPT-3-level MMLU got ~{round(ratio, -1):,.0f}x cheaper "
                    f"({first['release_date']:%b %Y} to {last['release_date']:%b %Y})",
              labels={"price": "USD per 1M tokens (log scale)", "release_date": ""})
fig.update_yaxes(type="log",
                 tickvals=[0.05, 0.1, 0.5, 1, 5, 10, 50],
                 ticktext=["$0.05", "$0.10", "$0.50", "$1", "$5", "$10", "$50"])
fig.update_traces(line_color="#4c9be8")

# events markers
events = load("events.csv", "event_date")
in_range = events["event_date"].between(s["release_date"].min(), s["release_date"].max())
events = events[in_range].sort_values("event_date")
print(events[["event_id", "event_date", "event_name"]])   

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

st.plotly_chart(fig)
st.caption("Source: Epoch AI. Lowest known price at this performance level. "
           "Epoch's data runs to February 2025; the last record low shown is "
           f"{last['release_date']:%b %Y}.")

# act 2
st.header("Act 2: Who adopted")
st.write("Chart placeholder")

# act 3
st.header("Act 3: What they built")
st.write("Chart placeholder")

# caveats and methodology
with st.expander("Caveats and methodology"):
    st.write("To be filled in.")










