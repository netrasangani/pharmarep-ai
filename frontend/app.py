from __future__ import annotations

import io
import os
from datetime import datetime, timezone
from typing import Any

import httpx
import pandas as pd
import plotly.express as px
import streamlit as st
from fpdf import FPDF

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")


def api_get(path: str, params: dict | None = None) -> Any:
    url = f"{API_BASE}{path}"
    with httpx.Client(timeout=60.0) as client:
        r = client.get(url, params=params)
        r.raise_for_status()
        return r.json()


def api_post(path: str, payload: dict) -> Any:
    url = f"{API_BASE}{path}"
    with httpx.Client(timeout=120.0) as client:
        r = client.post(url, json=payload)
        r.raise_for_status()
        return r.json()


def build_pdf_memo(briefing: str, kpis: dict, territory_df: pd.DataFrame) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "PharmaRep AI — Weekly Territory Memo", ln=True)
    pdf.set_font("Helvetica", size=11)
    pdf.cell(0, 8, datetime.now(timezone.utc).strftime("Generated (UTC): %Y-%m-%d %H:%M"), ln=True)
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "KPI snapshot", ln=True)
    pdf.set_font("Helvetica", size=10)
    for k, v in kpis.items():
        pdf.multi_cell(0, 6, f"- {k.replace('_', ' ').title()}: {v}")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Territory revenue (90d view)", ln=True)
    pdf.set_font("Helvetica", size=9)
    if not territory_df.empty:
        for _, row in territory_df.iterrows():
            pdf.multi_cell(
                0,
                5,
                f"{row.get('territory')}: total {row.get('total_revenue')} "
                f"(avg/day {row.get('avg_daily_revenue')})",
            )
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Executive briefing", ln=True)
    pdf.set_font("Helvetica", size=10)
    for paragraph in briefing.split("\n"):
        pdf.multi_cell(0, 6, paragraph or " ")
    out = pdf.output(dest="S")
    if isinstance(out, (bytes, bytearray)):
        return bytes(out)
    return str(out).encode("latin-1", errors="replace")


st.set_page_config(page_title="PharmaRep AI", layout="wide", initial_sidebar_state="expanded")
st.title("PharmaRep AI")
st.caption("Production-style pharma sales intelligence — NL queries, targeting, and GenAI briefings.")

with st.sidebar:
    st.header("Configuration")
    st.text(f"API: {API_BASE}")
    if st.button("Check API health"):
        try:
            h = api_get("/health")
            st.success(h)
        except Exception as exc:
            st.error(f"Health check failed: {exc}")

tab_chat, tab_dash, tab_target = st.tabs(["Conversational analytics", "KPI dashboard", "Doctor targeting"])

with tab_chat:
    st.subheader("Ask your data")
    q = st.text_input(
        "Natural language question",
        value="Show top prescribers for Lipitor in the last 60 days",
    )
    if st.button("Run query", type="primary"):
        with st.spinner("Parsing intent and executing safe SQL..."):
            try:
                resp = api_post("/ask", {"question": q})
                st.markdown(f"**Intent:** `{resp.get('intent')}` — {resp.get('explanation')}")
                st.json(resp.get("entities", {}), expanded=False)
                if resp.get("sql"):
                    st.code(resp["sql"], language="sql")
                rows = resp.get("rows") or []
                if rows:
                    st.dataframe(pd.DataFrame(rows), use_container_width=True)
                else:
                    st.info("No rows returned.")
            except Exception as exc:
                st.error(f"Request failed: {exc}")

with tab_dash:
    st.subheader("Field performance")
    try:
        dash = api_get("/analytics/dashboard-data")
        kpis = dash.get("kpis", {})
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Active HCPs", f"{kpis.get('total_doctors', 0):,}")
        c2.metric("Rx events (60d)", f"{kpis.get('prescriptions_60d', 0):,}")
        c3.metric("Visits (30d)", f"{kpis.get('visits_30d', 0):,}")
        c4.metric("Declining alerts", f"{kpis.get('declining_prescribers', 0):,}")

        tdf = pd.DataFrame(dash.get("territory_chart", []))
        sdf = pd.DataFrame(dash.get("specialty_chart", []))

        col_a, col_b = st.columns(2)
        with col_a:
            if not tdf.empty:
                fig_t = px.bar(
                    tdf,
                    x="territory",
                    y="total_revenue",
                    title="Territory revenue (rolling 90d)",
                )
                st.plotly_chart(fig_t, use_container_width=True)
        with col_b:
            if not sdf.empty:
                fig_s = px.pie(sdf, names="specialty", values="rx_count", title="Rx mix by specialty (60d)")
                st.plotly_chart(fig_s, use_container_width=True)

        st.subheader("Top active prescribers (60d)")
        st.dataframe(pd.DataFrame(dash.get("top_doctors", [])), use_container_width=True)

        st.subheader("Weekly territory briefing")
        if st.button("Generate executive briefing"):
            with st.spinner("Aggregating analytics and calling LLM (if configured)..."):
                try:
                    br = api_get("/analytics/weekly-briefing")
                    st.session_state["briefing"] = br.get("briefing", "")
                    st.session_state["briefing_src"] = br.get("source", {})
                except Exception as exc:
                    st.error(str(exc))
        if st.session_state.get("briefing"):
            st.markdown(st.session_state["briefing"])

        memo_bytes = None
        try:
            br_text = st.session_state.get("briefing") or ""
            if br_text and not tdf.empty:
                memo_bytes = build_pdf_memo(br_text, kpis, tdf)
        except Exception:
            memo_bytes = None

        if memo_bytes:
            st.download_button(
                label="Download PDF memo",
                data=memo_bytes,
                file_name="pharmarep_weekly_memo.pdf",
                mime="application/pdf",
            )
    except Exception as exc:
        st.error(f"Dashboard load failed: {exc}")

with tab_target:
    st.subheader("Cosine similarity targeting")
    doctor_id = st.number_input("Source doctor id", min_value=1, max_value=500, value=1, step=1)
    top_k = st.slider("Neighbors", min_value=3, max_value=15, value=8)
    if st.button("Find similar doctors"):
        try:
            sim = api_get(f"/doctors/similar/{int(doctor_id)}", params={"top_k": top_k})
            neigh = sim.get("neighbors", [])
            st.dataframe(pd.DataFrame(neigh), use_container_width=True)
        except Exception as exc:
            st.error(str(exc))

    st.markdown(
        "Feature space blends **Rx frequency**, **specialty**, **recency**, "
        "**territory revenue context**, and **tier** — see `doctor_targeting_service`."
    )
