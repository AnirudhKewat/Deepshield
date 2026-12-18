"""DeepShield Investigator Dashboard (Streamlit)."""

import os
from pathlib import Path
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="DeepShield | Digital Forensics Platform",
    page_icon="🛡️",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #0b1628; color: #e2e8f0; }
    .block-container { padding-top: 1.5rem; }
    h1, h2, h3 { color: #93c5fd; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🛡️ DEEPSHIELD — Multimodal Digital Forensics Platform")
st.caption("Investigate. Analyze. Verify. Preserve. | Evidence-Aware Multimodal Fusion (EAMF)")

page = st.sidebar.radio(
    "Navigation",
    ["Investigation Dashboard", "New Investigation & Upload", "Evidence & Case Management"],
)


def api_get(path: str):
    resp = requests.get(f"{API_BASE}{path}", timeout=30)
    resp.raise_for_status()
    return resp.json()


def api_post(path: str, **kwargs):
    resp = requests.post(f"{API_BASE}{path}", timeout=60, **kwargs)
    resp.raise_for_status()
    return resp.json()


if page == "Investigation Dashboard":
    st.subheader("Investigation Overview")
    try:
        cases = api_get("/api/cases")
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Cases", len(cases))
        c2.metric("Total Evidence Files", sum(c.get("evidence_count", 0) for c in cases))
        c3.metric("Open Cases", sum(1 for c in cases if c.get("status") == "open"))

        if cases:
            st.dataframe(cases, use_container_width=True)
        else:
            st.info("No investigations yet. Create one in 'New Investigation & Upload'.")
    except Exception as exc:
        st.error(f"Could not connect to DeepShield API at {API_BASE}: {exc}")

elif page == "New Investigation & Upload":
    st.subheader("Create Case & Submit Digital Evidence")
    with st.form("new_case_form"):
        title = st.text_input("Case Title", placeholder="e.g., Suspected Synthetic Spokesperson Video")
        investigator = st.text_input("Investigator", value="Lead Investigator")
        notes = st.text_area("Investigation Notes")
        submitted = st.form_submit_button("Create Case")
        if submitted and title:
            case = api_post(
                "/api/cases",
                json={"title": title, "investigator": investigator, "notes": notes},
            )
            st.session_state["active_case_id"] = case["id"]
            st.success(f"Created Case: {case['id']}")

    case_id = st.text_input("Active Case ID", value=st.session_state.get("active_case_id", ""))
    uploaded = st.file_uploader(
        "Upload Evidence (Image, Video, or Audio)",
        type=["jpg", "jpeg", "png", "webp", "bmp", "mp4", "avi", "mov", "wav", "mp3"],
    )
    if uploaded and case_id and st.button("Acquire & Analyze Evidence"):
        with st.spinner("Preserving original, computing SHA-256, and extracting metadata..."):
            ev = api_post(
                "/api/evidence/upload",
                data={"case_id": case_id},
                files={"file": (uploaded.name, uploaded.getvalue())},
            )
        st.success(f"Acquired {ev['id']} | SHA-256: `{ev['sha256_hash']}`")
        st.json({"metadata": ev["metadata"], "provenance": ev["provenance"]})

        endpoint = f"/api/analyze/{ev['media_type']}/{ev['id']}"
        with st.spinner(f"Running {ev['media_type']} forensic detectors & EAMF..."):
            job = api_post(endpoint)

        st.markdown(f"### Finding: `{job['overall_label']}`")
        st.write(job["summary"])
        st.caption(f"Limitations: {job['limitations']}")
        if job["model_runs"]:
            st.table(job["model_runs"])

elif page == "Evidence & Case Management":
    st.subheader("Case & Evidence Explorer")
    case_id = st.text_input("Enter Case ID", value=st.session_state.get("active_case_id", ""))
    if case_id and st.button("Load Case"):
        case_data = api_get(f"/api/cases/{case_id}")
        st.json(case_data)
        if st.button("Generate PDF Report"):
            rep = api_post(f"/api/reports/{case_id}")
            st.success(f"Report generated: {rep['file_path']}")
            if Path(rep["file_path"]).exists():
                st.download_button(
                    "Download PDF Report",
                    data=Path(rep["file_path"]).read_bytes(),
                    file_name=f"{case_id}_report.pdf",
                    mime="application/pdf",
                )
