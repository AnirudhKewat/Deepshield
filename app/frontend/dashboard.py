"""DeepShield Investigator Dashboard (Streamlit) — Material 3 Inspired UI (v1.1.0)."""

import os
from pathlib import Path
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="DeepShield v1.1 | Digital Forensics",
    page_icon="🛡️",
    layout="wide",
)

# Material 3 inspired dark tonal surface styling
st.markdown(
    """
    <style>
    .stApp {
        background-color: #0f141c;
        color: #e3e8ef;
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }
    .block-container { padding-top: 1.5rem; max-width: 1180px; }
    h1, h2, h3 { color: #a8c7fa; font-weight: 600; }
    .m3-card {
        background-color: #1a222e;
        border: 1px solid #2b3648;
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }
    .m3-verdict-low {
        background-color: #112a22;
        border: 1px solid #2e7d5b;
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
    }
    .m3-verdict-inconclusive {
        background-color: #2b2312;
        border: 1px solid #b5892a;
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
    }
    .m3-verdict-high {
        background-color: #2e1519;
        border: 1px solid #c94a58;
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
    }
    .m3-pill {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        background-color: #243247;
        color: #a8c7fa;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

FRIENDLY_MODEL_NAMES = {
    "DeepShield-SpatialELA": ("Compression & Editing Check", "Looks for areas that were re-saved, spliced, or edited."),
    "DeepShield-FreqFFT": ("Pixel Pattern Check", "Checks hidden frequency patterns often left by AI generators."),
    "DeepShield-FaceRegion": ("Face Consistency Check", "Compares facial sharpness and blending against the background."),
    "DeepShield-VideoFreq": ("Frame Pattern Check", "Scans sampled video frames for AI generation patterns."),
    "DeepShield-VideoFace": ("Video Face Check", "Inspects detected faces across video frames."),
    "DeepShield-TemporalFlow": ("Motion & Flicker Check", "Looks for unnatural frame-to-frame flicker over time."),
    "DeepShield-AudioSpectral": ("Voice & Audio Check", "Scans audio segments for synthetic speech or vocoder artifacts."),
}


def api_get(path: str):
    resp = requests.get(f"{API_BASE}{path}", timeout=30)
    resp.raise_for_status()
    return resp.json()


def api_post(path: str, **kwargs):
    resp = requests.post(f"{API_BASE}{path}", timeout=60, **kwargs)
    resp.raise_for_status()
    return resp.json()


def render_friendly_verdict(job: dict):
    """Display a plain-English verdict card that anyone can understand."""
    label = job.get("overall_label", "INCONCLUSIVE")
    score = job.get("fused_score")
    uncertainty = job.get("uncertainty")
    risk_pct = int(round((score or 0.5) * 100))

    if label == "LOW_MANIPULATION_RISK":
        css_cls = "m3-verdict-low"
        headline = "✅ Likely Authentic (Low Manipulation Risk)"
        meaning = (
            "Our checks did not find strong signs of AI generation or digital tampering. "
            "However, no automated tool is 100% certain—always consider the source."
        )
    elif label == "ELEVATED_MANIPULATION_RISK":
        css_cls = "m3-verdict-high"
        headline = "⚠️ Potential Manipulation Detected (Elevated Risk)"
        meaning = (
            "Multiple forensic checks found unusual patterns consistent with editing or AI synthesis. "
            "We recommend reviewing the visual evidence and metadata before trusting this media."
        )
    else:
        css_cls = "m3-verdict-inconclusive"
        headline = "🔍 Needs Human Review (Inconclusive)"
        meaning = (
            "The detectors either disagreed with each other or the file quality was too low to be sure. "
            "Rather than guessing, DeepShield marks this as Inconclusive."
        )

    st.markdown(
        f"""
        <div class="{css_cls}">
            <div style="font-size: 1.35rem; font-weight: 700; margin-bottom: 0.4rem;">{headline}</div>
            <div style="font-size: 1rem; opacity: 0.95; margin-bottom: 0.6rem;">{meaning}</div>
            <span class="m3-pill">Risk Indicator: {risk_pct}%</span>
            <span class="m3-pill" style="margin-left: 0.5rem;">Uncertainty: {int(round((uncertainty or 0) * 100))}%</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_friendly_checks(model_runs: list[dict]):
    """Show each detector's result in plain English."""
    st.markdown("#### What Each Check Found")
    for mr in model_runs:
        name = mr["model_name"]
        friendly_title, friendly_desc = FRIENDLY_MODEL_NAMES.get(
            name, (name, "Forensic signal analysis.")
        )
        cal_pct = int(round(mr["calibrated_score"] * 100))
        rel_pct = int(round(mr["reliability"] * 100))

        if rel_pct < 40:
            status_text = "Skipped / Low Confidence (not enough signal in this file)"
        elif cal_pct >= 65:
            status_text = f"Unusual patterns noticed ({cal_pct}% risk)"
        elif cal_pct <= 35:
            status_text = f"Looks normal ({cal_pct}% risk)"
        else:
            status_text = f"Borderline / Mixed signal ({cal_pct}% risk)"

        st.markdown(
            f"""
            <div class="m3-card" style="padding: 0.9rem 1.2rem; margin-bottom: 0.6rem;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <strong>{friendly_title}</strong>
                    <span class="m3-pill">{status_text}</span>
                </div>
                <div style="font-size: 0.88rem; color: #9fb0c7; margin-top: 0.3rem;">
                    {friendly_desc} (Check reliability: {rel_pct}%)
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


st.title("🛡️ DeepShield — Digital Media Forensics")
st.caption("v1.1.0 • Investigate. Analyze. Verify. Preserve.")

page = st.sidebar.radio(
    "Workspace",
    ["🏠 Overview", "🔍 New Investigation", "📁 Cases & Reports"],
)

if page == "🏠 Overview":
    st.subheader("Investigation Dashboard")
    try:
        cases = api_get("/api/cases")
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Investigations", len(cases))
        c2.metric("Evidence Files", sum(c.get("evidence_count", 0) for c in cases))
        c3.metric("Active Cases", sum(1 for c in cases if c.get("status") == "open"))

        if cases:
            st.markdown("#### Recent Cases")
            st.dataframe(cases, use_container_width=True)
        else:
            st.info("No investigations yet. Head to **New Investigation** to upload your first file.")
    except Exception as exc:
        st.error(f"Could not connect to DeepShield API at {API_BASE}: {exc}")

elif page == "🔍 New Investigation":
    st.subheader("Start a New Investigation")
    with st.form("new_case_form"):
        title = st.text_input("Case Title", placeholder="e.g., Verify Viral Video Clip")
        investigator = st.text_input("Your Name", value="Lead Investigator")
        notes = st.text_area("Notes (optional)", placeholder="Where did this file come from?")
        submitted = st.form_submit_button("Create Case")
        if submitted and title:
            case = api_post(
                "/api/cases",
                json={"title": title, "investigator": investigator, "notes": notes},
            )
            st.session_state["active_case_id"] = case["id"]
            st.success(f"Case created! ID: **{case['id']}**")

    case_id = st.text_input("Active Case ID", value=st.session_state.get("active_case_id", ""))
    uploaded = st.file_uploader(
        "Upload an Image, Video, or Audio File",
        type=["jpg", "jpeg", "png", "webp", "bmp", "mp4", "avi", "mov", "wav", "mp3"],
    )
    if uploaded and case_id and st.button("Analyze File", type="primary"):
        with st.spinner("Securing original file & checking metadata..."):
            ev = api_post(
                "/api/evidence/upload",
                data={"case_id": case_id},
                files={"file": (uploaded.name, uploaded.getvalue())},
            )
        st.success(f"File secured ({ev['id']}) • Digital Fingerprint (SHA-256): `{ev['sha256_hash'][:16]}...`")

        endpoint = f"/api/analyze/{ev['media_type']}/{ev['id']}"
        with st.spinner("Running forensic checks..."):
            job = api_post(endpoint)

        render_friendly_verdict(job)
        if job.get("model_runs"):
            render_friendly_checks(job["model_runs"])

        # Show visual artifacts if generated (e.g., heatmap or spectrogram)
        ev_details = api_get(f"/api/evidence/{ev['id']}")
        visuals = [a for a in ev_details.get("artifacts", []) if a["type"] in ("heatmap", "spectrogram")]
        if visuals:
            st.markdown("#### Visual Evidence")
            for v in visuals:
                if Path(v["file_path"]).exists():
                    st.image(v["file_path"], caption=v["description"], use_container_width=True)

        st.caption(f"Important note: {job.get('limitations', '')}")

elif page == "📁 Cases & Reports":
    st.subheader("Case History & PDF Reports")
    case_id = st.text_input("Enter Case ID", value=st.session_state.get("active_case_id", ""))
    if case_id:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Load Case Details"):
                case_data = api_get(f"/api/cases/{case_id}")
                st.json(case_data)
        with col2:
            if st.button("Generate PDF Report", type="primary"):
                rep = api_post(f"/api/reports/{case_id}")
                st.success("PDF Report ready!")
                if Path(rep["file_path"]).exists():
                    st.download_button(
                        "⬇️ Download PDF Report",
                        data=Path(rep["file_path"]).read_bytes(),
                        file_name=f"{case_id}_report.pdf",
                        mime="application/pdf",
                    )
