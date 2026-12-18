"""DeepShield Investigator Dashboard (Streamlit) — Cyber-Forensic Command Center."""

import os
from pathlib import Path
import plotly.graph_objects as go
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="DeepShield | Forensic Command Center",
    page_icon="🛡️",
    layout="wide",
)

# Modern Cyber-Forensic Glassmorphic CSS
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    .stApp {
        background: radial-gradient(circle at 15% 10%, #13223a 0%, #090e17 55%, #060910 100%);
        color: #e6edf7;
        font-family: 'Inter', sans-serif;
    }
    .block-container { padding-top: 1.2rem; max-width: 1240px; }
    .hero-banner {
        background: linear-gradient(135deg, rgba(26, 45, 77, 0.85) 0%, rgba(14, 23, 38, 0.92) 100%);
        border: 1px solid rgba(96, 165, 250, 0.28);
        border-radius: 20px;
        padding: 1.6rem 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #93c5fd 60%, #38bdf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 0.95rem;
        margin-top: 0.3rem;
    }
    .kpi-card {
        background: rgba(20, 30, 48, 0.72);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 16px;
        padding: 1.2rem 1.4rem;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        border-color: rgba(56, 189, 248, 0.5);
    }
    .kpi-label { font-size: 0.82rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.06em; }
    .kpi-value { font-size: 2.1rem; font-weight: 800; color: #f8fafc; margin-top: 0.25rem; }
    .case-row {
        background: rgba(18, 27, 43, 0.75);
        border: 1px solid rgba(148, 163, 184, 0.14);
        border-radius: 14px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.65rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .pill {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(56, 189, 248, 0.15);
        color: #7dd3fc;
        border: 1px solid rgba(56, 189, 248, 0.3);
    }
    .pill-green {
        background: rgba(34, 197, 94, 0.15);
        color: #86efac;
        border: 1px solid rgba(34, 197, 94, 0.35);
    }
    .pill-amber {
        background: rgba(245, 158, 11, 0.15);
        color: #fcd34d;
        border: 1px solid rgba(245, 158, 11, 0.35);
    }
    .pill-red {
        background: rgba(239, 68, 68, 0.15);
        color: #fca5a5;
        border: 1px solid rgba(239, 68, 68, 0.35);
    }
    .verdict-box {
        border-radius: 18px;
        padding: 1.4rem 1.6rem;
        margin: 1rem 0;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

FRIENDLY_MODEL_NAMES = {
    "DeepShield-SpatialELA": ("Compression & Editing Check", "Detects re-saved, spliced, or edited regions."),
    "DeepShield-FreqFFT": ("Pixel Pattern Check", "Finds hidden frequency artifacts left by AI generators."),
    "DeepShield-FaceRegion": ("Face Consistency Check", "Compares facial sharpness against the background."),
    "DeepShield-VideoFreq": ("Frame Pattern Check", "Scans sampled video frames for AI synthesis."),
    "DeepShield-VideoFace": ("Video Face Check", "Inspects detected faces across video frames."),
    "DeepShield-TemporalFlow": ("Motion & Flicker Check", "Detects unnatural frame-to-frame flicker."),
    "DeepShield-AudioSpectral": ("Voice & Audio Check", "Scans audio segments for synthetic speech artifacts."),
}


def api_get(path: str):
    resp = requests.get(f"{API_BASE}{path}", timeout=30)
    resp.raise_for_status()
    return resp.json()


def api_post(path: str, **kwargs):
    resp = requests.post(f"{API_BASE}{path}", timeout=60, **kwargs)
    resp.raise_for_status()
    return resp.json()


def render_risk_gauge(risk_pct: int, label: str):
    """Render an interactive Plotly gauge for manipulation risk."""
    color = "#22c55e" if risk_pct <= 39 else ("#ef4444" if risk_pct >= 61 else "#f59e0b")
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=risk_pct,
            number={"suffix": "%", "font": {"size": 36, "color": "#f8fafc"}},
            title={"text": "Manipulation Risk", "font": {"size": 14, "color": "#94a3b8"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#64748b"},
                "bar": {"color": color},
                "bgcolor": "rgba(15, 23, 42, 0.6)",
                "borderwidth": 1,
                "bordercolor": "#334155",
                "steps": [
                    {"range": [0, 40], "color": "rgba(34, 197, 94, 0.12)"},
                    {"range": [40, 60], "color": "rgba(245, 158, 11, 0.12)"},
                    {"range": [60, 100], "color": "rgba(239, 68, 68, 0.12)"},
                ],
            },
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=230,
        margin=dict(l=20, r=20, t=40, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_detector_chart(model_runs: list[dict]):
    """Render a horizontal bar chart of individual forensic checks."""
    names = [FRIENDLY_MODEL_NAMES.get(m["model_name"], (m["model_name"], ""))[0] for m in model_runs]
    scores = [round(m["calibrated_score"] * 100, 1) for m in model_runs]
    colors = ["#ef4444" if s >= 65 else ("#22c55e" if s <= 35 else "#f59e0b") for s in scores]

    fig = go.Figure(
        go.Bar(
            x=scores,
            y=names,
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{s}%" for s in scores],
            textposition="auto",
        )
    )
    fig.update_layout(
        title=dict(text="Individual Forensic Check Scores", font=dict(size=15, color="#e2e8f0")),
        xaxis=dict(range=[0, 100], title="Risk Indicator (%)", color="#94a3b8", gridcolor="rgba(148,163,184,0.1)"),
        yaxis=dict(color="#e2e8f0"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=230,
        margin=dict(l=10, r=20, t=40, b=30),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_friendly_verdict(job: dict):
    """Display a plain-English verdict card + interactive charts."""
    label = job.get("overall_label", "INCONCLUSIVE")
    score = job.get("fused_score")
    uncertainty = job.get("uncertainty")
    risk_pct = int(round((score or 0.5) * 100))
    unc_pct = int(round((uncertainty or 0) * 100))

    if label == "LOW_MANIPULATION_RISK":
        bg = "linear-gradient(135deg, rgba(16, 55, 40, 0.85), rgba(11, 32, 26, 0.9))"
        border = "#22c55e"
        headline = "✅ Likely Authentic — Low Manipulation Risk"
        meaning = "Our forensic checks did not find strong signs of AI generation or digital tampering."
    elif label == "ELEVATED_MANIPULATION_RISK":
        bg = "linear-gradient(135deg, rgba(69, 20, 27, 0.85), rgba(38, 13, 18, 0.9))"
        border = "#ef4444"
        headline = "⚠️ Potential Manipulation Detected"
        meaning = "Multiple checks found unusual patterns consistent with editing or AI synthesis."
    else:
        bg = "linear-gradient(135deg, rgba(61, 45, 16, 0.85), rgba(34, 25, 11, 0.9))"
        border = "#f59e0b"
        headline = "🔍 Needs Human Review (Inconclusive)"
        meaning = "Detectors disagreed or the file quality was too low for a confident automated verdict."

    st.markdown(
        f"""
        <div class="verdict-box" style="background: {bg}; border: 1px solid {border};">
            <div style="font-size: 1.4rem; font-weight: 800;">{headline}</div>
            <div style="font-size: 1rem; color: #e2e8f0; margin: 0.45rem 0 0.8rem 0;">{meaning}</div>
            <span class="pill">Risk Score: {risk_pct}%</span>
            <span class="pill" style="margin-left: 0.5rem;">Uncertainty: {unc_pct}%</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1, 1.4])
    with c1:
        render_risk_gauge(risk_pct, label)
    with c2:
        if job.get("model_runs"):
            render_detector_chart(job["model_runs"])


# Hero Header
st.markdown(
    """
    <div class="hero-banner">
        <div>
            <div class="hero-title">🛡️ DeepShield Forensic Command Center</div>
            <div class="hero-sub">Multimodal AI Digital Forensics • Evidence-Aware Multimodal Fusion (EAMF) • v1.1.0</div>
        </div>
        <span class="pill pill-green">● SYSTEM ONLINE</span>
    </div>
    """,
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "Navigation",
    ["🏠 Command Overview", "🔍 New Investigation", "📁 Cases & PDF Reports"],
)

if page == "🏠 Command Overview":
    try:
        cases = api_get("/api/cases")
        total_ev = sum(c.get("evidence_count", 0) for c in cases)
        open_cases = sum(1 for c in cases if c.get("status") == "open")

        k1, k2, k3 = st.columns(3)
        k1.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Total Investigations</div><div class="kpi-value">{len(cases)}</div></div>',
            unsafe_allow_html=True,
        )
        k2.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Secured Evidence Files</div><div class="kpi-value">{total_ev}</div></div>',
            unsafe_allow_html=True,
        )
        k3.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Active Cases</div><div class="kpi-value">{open_cases}</div></div>',
            unsafe_allow_html=True,
        )

        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("Recent Investigations")
        if not cases:
            st.info("No investigations yet. Switch to **New Investigation** to analyze your first file.")
        else:
            for c in cases[:8]:
                st.markdown(
                    f"""
                    <div class="case-row">
                        <div>
                            <strong style="font-size:1.05rem; color:#f8fafc;">{c['title']}</strong>
                            <div style="font-size:0.82rem; color:#94a3b8; margin-top:0.2rem;">
                                {c['id']} • Investigator: {c['investigator']} • Created: {c['created_at'][:19].replace('T', ' ')} UTC
                            </div>
                        </div>
                        <div>
                            <span class="pill">{c['evidence_count']} file(s)</span>
                            <span class="pill pill-green" style="margin-left:0.4rem;">{c['status'].upper()}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    except Exception as exc:
        st.error(f"Could not connect to DeepShield API at {API_BASE}: {exc}")

elif page == "🔍 New Investigation":
    st.subheader("Create Case & Analyze Media")
    with st.form("new_case_form"):
        c1, c2 = st.columns([2, 1])
        title = c1.text_input("Case Title", placeholder="e.g., Verify Viral Spokesperson Clip")
        investigator = c2.text_input("Investigator", value="Lead Investigator")
        notes = st.text_area("Notes (optional)", placeholder="Source URL, context, or observations...")
        if st.form_submit_button("Create Case") and title:
            case = api_post("/api/cases", json={"title": title, "investigator": investigator, "notes": notes})
            st.session_state["active_case_id"] = case["id"]
            st.success(f"Case created: **{case['id']}**")

    case_id = st.text_input("Active Case ID", value=st.session_state.get("active_case_id", ""))
    uploaded = st.file_uploader(
        "Drop an Image, Video, or Audio File",
        type=["jpg", "jpeg", "png", "webp", "bmp", "mp4", "avi", "mov", "wav", "mp3"],
    )
    if uploaded and case_id and st.button("🚀 Run Forensic Analysis", type="primary"):
        with st.spinner("Preserving original & computing SHA-256 fingerprint..."):
            ev = api_post(
                "/api/evidence/upload",
                data={"case_id": case_id},
                files={"file": (uploaded.name, uploaded.getvalue())},
            )
        st.success(f"Secured `{ev['id']}` • SHA-256: `{ev['sha256_hash'][:20]}...`")

        with st.spinner("Running multimodal detectors & EAMF..."):
            job = api_post(f"/api/analyze/{ev['media_type']}/{ev['id']}")

        render_friendly_verdict(job)

        ev_details = api_get(f"/api/evidence/{ev['id']}")
        visuals = [a for a in ev_details.get("artifacts", []) if a["type"] in ("heatmap", "spectrogram")]
        if visuals:
            st.markdown("#### Visual Evidence Comparison")
            for v in visuals:
                if Path(v["file_path"]).exists():
                    if ev["media_type"] == "image":
                        col_orig, col_heat = st.columns(2)
                        col_orig.image(uploaded.getvalue(), caption="Original Uploaded Image", use_container_width=True)
                        col_heat.image(v["file_path"], caption=v["description"], use_container_width=True)
                    else:
                        st.image(v["file_path"], caption=v["description"], use_container_width=True)

        st.caption(f"Limitations: {job.get('limitations', '')}")

elif page == "📁 Cases & PDF Reports":
    st.subheader("Case Explorer & Reproducible PDF Reports")
    case_id = st.text_input("Enter Case ID", value=st.session_state.get("active_case_id", ""))
    if case_id:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Load Case Record"):
                st.json(api_get(f"/api/cases/{case_id}"))
        with col2:
            if st.button("📄 Generate PDF Report", type="primary"):
                rep = api_post(f"/api/reports/{case_id}")
                st.success("PDF Report generated!")
                if Path(rep["file_path"]).exists():
                    st.download_button(
                        "⬇️ Download Forensic PDF",
                        data=Path(rep["file_path"]).read_bytes(),
                        file_name=f"{case_id}_report.pdf",
                        mime="application/pdf",
                    )
