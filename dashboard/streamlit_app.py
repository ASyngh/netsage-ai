"""Professional Streamlit front end for NetSage AI."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.services.case_service import load_cases
from app.utils.storage import load_json

st.set_page_config(page_title="NetSage AI", page_icon="🌐", layout="wide")
st.title("NetSage AI")
st.caption("AI-assisted network troubleshooting with human review")
st.warning("NetSage AI is advisory. It does not apply network changes; all remediation requires human review.")

api_url = st.sidebar.text_input("API URL", os.getenv("API_URL", "http://localhost:8000"))
page = st.sidebar.radio("Workspace", ["Case Explorer", "Human Review", "Dashboard", "Responsible AI"])
try:
    cases = load_cases()
except Exception as exc:
    st.error(str(exc)); st.stop()

if "diagnosis" not in st.session_state:
    st.session_state.diagnosis = None

if page == "Case Explorer":
    ids = [f"{c['case_id']} — {c['title']}" for c in cases]
    selected = cases[ids.index(st.selectbox("Troubleshooting case", ids))]
    st.subheader(selected["title"])
    left, right = st.columns(2)
    left.metric("Severity", selected["severity"]); right.metric("Concept", selected["concept"])
    st.write("**Symptom:**", selected["symptom"])
    st.write("**Topology:**", selected["topology_note"])
    with st.expander("Supplied Cisco show-command outputs", expanded=True): st.code(selected["show_outputs"], language="text")
    if st.button("Run This Case Through NetSage AI", type="primary"):
        try:
            response = requests.post(f"{api_url}/diagnose", json={"case_id": selected["case_id"]}, timeout=35)
            response.raise_for_status(); st.session_state.diagnosis = response.json(); st.success("Diagnosis generated — waiting for human review.")
        except requests.RequestException as exc: st.error(f"Could not reach the backend: {exc}")
    if st.session_state.diagnosis and st.session_state.diagnosis["case_id"] == selected["case_id"]:
        diagnosis = st.session_state.diagnosis
        st.subheader("AI diagnosis (advisory)")
        st.json(diagnosis)
    if st.checkbox("Show expected answer (demo/evaluation only)"):
        st.info(f"Expected fault: {selected['expected_fault']}\n\nOSI layer: {selected['expected_osi_layer']}")

elif page == "Human Review":
    diagnosis = st.session_state.diagnosis
    if not diagnosis: st.info("Run a case diagnosis first.")
    else:
        st.subheader(f"Review {diagnosis['case_id']}")
        status = st.radio("Decision", ["ACCEPTED", "EDITED", "REJECTED"], horizontal=True)
        reviewer = st.text_input("Reviewer name")
        comment = st.text_area("Review comment (required for rejection)")
        verification = st.text_input("Verification result", "Pending verification")
        edited = None
        if status == "EDITED":
            edited_text = st.text_area("Edited diagnosis JSON", json.dumps(diagnosis, indent=2), height=420)
            try: edited = json.loads(edited_text); edited["review_status"] = "EDITED"
            except json.JSONDecodeError: st.error("Edited diagnosis must be valid JSON.")
        if st.button("Save human review", type="primary"):
            payload = {"case_id": diagnosis["case_id"], "reviewer_name": reviewer, "review_status": status,
                       "original_ai_diagnosis": diagnosis, "edited_diagnosis": edited,
                       "review_comment": comment, "verification_result": verification}
            try:
                response = requests.post(f"{api_url}/reviews", json=payload, timeout=15); response.raise_for_status()
                st.success("Review saved. The original AI diagnosis remains preserved.")
            except requests.RequestException as exc: st.error(f"Review was not saved: {exc}")

elif page == "Dashboard":
    frame = pd.DataFrame(cases); reviews = pd.DataFrame(load_json(ROOT / "data" / "reviews.json", []))
    total_reviews = len(reviews); accepted = int((reviews.get("review_status", pd.Series(dtype=str)) == "ACCEPTED").sum())
    agreement = 100 * accepted / total_reviews if total_reviews else 0
    a, b, c = st.columns(3); a.metric("Cases", len(frame)); b.metric("Reviewed diagnoses", total_reviews); c.metric("AI-human agreement", f"{agreement:.1f}%")
    col1, col2 = st.columns(2)
    col1.plotly_chart(px.bar(frame["concept"].value_counts().reset_index(), x="concept", y="count", title="Cases by issue type"), use_container_width=True)
    col2.plotly_chart(px.pie(frame, names="severity", title="Cases by severity"), use_container_width=True)
    if total_reviews:
        st.plotly_chart(px.pie(reviews, names="review_status", title="Review outcomes"), use_container_width=True)
        st.dataframe(reviews[["case_id", "review_status", "reviewer_name", "timestamp"]], use_container_width=True)
    else: st.info("Review outcomes and agreement update as human reviews are saved.")

else:
    records = load_json(ROOT / "data" / "responsible_ai_log.json", [])
    st.subheader("Responsible AI corrections")
    st.caption("NetSage AI is a decision-support system. Human reviewers remain responsible for final diagnosis and remediation.")
    st.metric("Total AI corrections", len(records))
    st.dataframe(pd.DataFrame(records), use_container_width=True)
