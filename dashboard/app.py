from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "output" / "site_performance_reports.xlsx"


st.set_page_config(page_title="Site Performance Agent", layout="wide")
st.title("Site Performance & Cash Flow Review")

if not REPORT_PATH.exists():
    st.warning("Run `python main.py` first to generate reports.")
    st.stop()

sales = pd.read_excel(REPORT_PATH, sheet_name="Progress Sales")
collections = pd.read_excel(REPORT_PATH, sheet_name="Progress Collections")
cash_flow = pd.read_excel(REPORT_PATH, sheet_name="Cash Flow Report")
risks = pd.read_excel(REPORT_PATH, sheet_name="Risk Register")
actions = pd.read_excel(REPORT_PATH, sheet_name="Owner Action Plan")

projects = sorted(set(cash_flow.get("project_name", pd.Series(dtype=str)).dropna().astype(str)))
selected_projects = st.sidebar.multiselect("Project", projects, default=projects)

if selected_projects:
    for frame in [sales, collections, cash_flow, risks, actions]:
        if "project_name" in frame.columns:
            frame.drop(frame[~frame["project_name"].isin(selected_projects)].index, inplace=True)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Risks", len(risks))
col2.metric("Red Risks", int((risks.get("severity", pd.Series(dtype=str)) == "red").sum()))
col3.metric("Net Cash Flow Cr", f"{cash_flow.get('net_cash_flow_cr', pd.Series(dtype=float)).sum():.2f}")
col4.metric("AOP Variance Cr", f"{cash_flow.get('variance_vs_aop_cr', pd.Series(dtype=float)).sum():.2f}")

left, right = st.columns(2)
with left:
    st.subheader("Cash Flow")
    if not cash_flow.empty and {"project_name", "net_cash_flow_cr"}.issubset(cash_flow.columns):
        st.plotly_chart(px.bar(cash_flow, x="project_name", y="net_cash_flow_cr", color="project_name"), use_container_width=True)
with right:
    st.subheader("Risk Heatmap")
    if not risks.empty and {"area", "severity"}.issubset(risks.columns):
        risk_counts = risks.groupby(["area", "severity"]).size().reset_index(name="count")
        st.plotly_chart(px.density_heatmap(risk_counts, x="area", y="severity", z="count"), use_container_width=True)

st.subheader("Owner Action Plan")
st.dataframe(actions, use_container_width=True, hide_index=True)

st.subheader("Risk Register")
st.dataframe(risks, use_container_width=True, hide_index=True)

with REPORT_PATH.open("rb") as file:
    st.download_button("Download Excel Report", file, file_name="site_performance_reports.xlsx")

