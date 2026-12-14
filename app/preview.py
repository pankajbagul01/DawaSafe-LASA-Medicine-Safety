"""Public research preview for deployments without the private app artifact bundle."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def _read_csv(name: str) -> pd.DataFrame:
    path = RESULTS / name
    if not path.is_file():
        raise FileNotFoundError(f"Required research summary is missing: {path}")
    return pd.read_csv(path)


def run() -> None:
    """Render only checked-in research results; no medicine screening is performed."""
    tiers = _read_csv("rq1_tier_counts.csv").set_index("Unnamed: 0")
    classes = _read_csv("rq1_by_therapeutic_class.csv")
    extension_path = RESULTS / "phase2_extension_audit.json"
    if not extension_path.is_file():
        raise FileNotFoundError(f"Required research summary is missing: {extension_path}")
    extension = json.loads(extension_path.read_text(encoding="utf-8"))
    same_names = _read_csv("rq4_same_name_brands.csv")

    strict = tiers["strict cut-off 0.9"]
    total = int(strict[["Critical", "High", "Moderate"]].sum())
    critical = int(strict["Critical"])

    st.title("DawaSafe")
    st.subheader("Research preview")
    st.caption("A machine-learning research project on look-alike/sound-alike medicine names in India.")
    st.warning(
        "Decision support and research only, not medical advice. Always confirm with your doctor or pharmacist.",
        icon="⚠️",
    )
    st.info(
        "Interactive prescription checking and brand-name screening are not enabled in this deployment. "
        "The processed medicine catalogue and model artifacts are not included in this repository; "
        "this preview displays the research summaries that are available here.",
        icon="ℹ️",
    )

    st.header("Market audit")
    st.write(
        "Analysis of the Indian medicine catalogue (about 2022). Counts below use the strict model-score "
        "cut-off of 0.9 and include pairs with different compositions."
    )
    a, b, c, d = st.columns(4)
    a.metric("Confusable brand-name pairs", f"{total:,}")
    b.metric("Involving a high-alert medicine", f"{critical:,}")
    c.metric("Brand stems with different-drug variants", f"{int(extension['same_manufacturer_stems']):,}")
    d.metric("Same names, unrelated compositions", f"{len(same_names):,}")

    st.subheader("Pairs by risk tier")
    st.caption("The number of flagged pairs depends strongly on the model-score cut-off.")
    chart = go.Figure(go.Bar(
        x=[int(strict[t]) for t in ("Critical", "High", "Moderate")],
        y=["Critical", "High", "Moderate"],
        orientation="h",
        marker_color=["#b42318", "#c2410c", "#b7791f"],
        text=[f"{int(strict[t]):,}" for t in ("Critical", "High", "Moderate")],
        textposition="outside",
    ))
    chart.update_layout(height=280, margin=dict(l=8, r=70, t=12, b=12), xaxis_title="Pairs")
    chart.update_yaxes(autorange="reversed")
    st.plotly_chart(chart, width="stretch", config={"displayModeBar": False})

    st.subheader("Most represented therapeutic classes")
    visible_classes = classes.loc[classes["class"] != "(unknown)"].nlargest(8, "total").sort_values("total")
    class_chart = go.Figure(go.Bar(
        x=visible_classes["total"],
        y=visible_classes["class"].str.replace("_", " ", regex=False).str.title(),
        orientation="h",
        marker_color="#1d4ed8",
        hovertemplate="%{y}: %{x:,} pairs<extra></extra>",
    ))
    class_chart.update_layout(height=360, margin=dict(l=8, r=24, t=12, b=12), xaxis_title="Pairs at declared threshold")
    st.plotly_chart(class_chart, width="stretch", config={"displayModeBar": False})
    st.caption(
        "Class counts use the declared model threshold (0.342), not the strict 0.9 cut-off above; "
        "one pair can involve more than one class."
    )

    with st.expander("What the research found"):
        st.markdown(
            """
            - On 161 published Indian test pairs, the learned audit model was competitive with the FDA-style
              baseline, but the measured difference was not conclusive.
            - Indian-pronunciation features did not improve ranking in the reported ablation.
            - The strict market-audit counts are screening estimates, not measured medication-error rates.
            - The catalogue dates from about 2022; real-world coverage and model performance have limitations.
            """
        )
    st.caption(
        "Source: checked-in project reports under `results/`. Raw medicine datasets, ISMP lists, the processed "
        "catalogue and trained model are not served by this preview."
    )
