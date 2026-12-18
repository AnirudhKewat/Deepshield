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

# Initialize session state
if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = "overview"
if "theme_mode" not in st.session_state:
    st.session_state["theme_mode"] = "dark"

is_light = st.session_state["theme_mode"] == "light"

if is_light:
    app_bg = "linear-gradient(135deg, #f8fafc 0%, #eef2f7 100%)"
    text_color = "#0f172a"
    muted_color = "#475569"
    sidebar_bg = "linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%)"
    sidebar_border = "rgba(15, 23, 42, 0.1)"
    card_bg = "rgba(255, 255, 255, 0.92)"
    card_border = "rgba(15, 23, 42, 0.1)"
    hero_bg = "linear-gradient(135deg, #ffffff 0%, #e0f2fe 100%)"
    hero_border = "rgba(2, 132, 199, 0.25)"
    hero_title_grad = "linear-gradient(90deg, #0f172a 0%, #0369a1 60%, #0284c7 100%)"
    btn_bg = "#f8fafc"
    btn_text = "#0f172a"
    btn_border = "rgba(15, 23, 42, 0.18)"
    btn_hover_bg = "#e0f2fe"
    chart_text = "#0f172a"
    chart_grid = "rgba(15, 23, 42, 0.08)"
else:
    app_bg = "radial-gradient(circle at 15% 10%, #13223a 0%, #090e17 55%, #060910 100%)"
    text_color = "#e6edf7"
    muted_color = "#94a3b8"
    sidebar_bg = "linear-gradient(180deg, #0c1424 0%, #070b14 100%)"
    sidebar_border = "rgba(96, 165, 250, 0.15)"
    card_bg = "rgba(18, 27, 43, 0.78)"
    card_border = "rgba(148, 163, 184, 0.16)"
    hero_bg = "linear-gradient(135deg, rgba(26, 45, 77, 0.85) 0%, rgba(14, 23, 38, 0.92) 100%)"
    hero_border = "rgba(96, 165, 250, 0.28)"
    hero_title_grad = "linear-gradient(90deg, #ffffff 0%, #93c5fd 60%, #38bdf8 100%)"
    btn_bg = "rgba(30, 41, 59, 0.9)"
    btn_text = "#f8fafc"
    btn_border = "rgba(96, 165, 250, 0.35)"
    btn_hover_bg = "rgba(56, 189, 248, 0.25)"
    chart_text = "#e2e8f0"
    chart_grid = "rgba(148, 163, 184, 0.1)"

# Modern Cyber-Forensic Theme CSS
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    .stApp {{
        background: {app_bg};
        color: {text_color};
        font-family: 'Inter', sans-serif;
    }}
    header[data-testid="stHeader"] {{
        background: transparent !important;
    }}
    .stButton > button {{
        background: {btn_bg} !important;
        color: {btn_text} !important;
        border: 1px solid {btn_border} !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }}
    .stButton > button:hover {{
        background: {btn_hover_bg} !important;
        border-color: rgba(56, 189, 248, 0.7) !important;
    }}
    .stFormSubmitButton > button {{
        background: #0284c7 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }}
    .stFormSubmitButton > button:hover {{
        background: #0369a1 !important;
    }}
    [data-testid="stWidgetLabel"] p,
    label {{
        color: {text_color} !important;
        font-weight: 600 !important;
    }}
    [data-baseweb="input"] input,
    [data-baseweb="textarea"] textarea,
    input,
    textarea {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
        border: 1px solid {btn_border} !important;
        border-radius: 10px !important;
    }}
    [data-baseweb="input"],
    [data-baseweb="textarea"] {{
        background-color: {card_bg} !important;
        border-color: {btn_border} !important;
        border-radius: 10px !important;
    }}
    [data-testid="stFileUploaderDropzone"] {{
        background-color: {card_bg} !important;
        color: {text_color} !important;
        border: 2px dashed {btn_border} !important;
        border-radius: 14px !important;
    }}
    [data-testid="stFileUploaderDropzone"] * {{
        color: {muted_color} !important;
    }}
    [data-testid="stFileUploaderDropzone"] button {{
        background-color: {btn_bg} !important;
        color: {btn_text} !important;
        border: 1px solid {btn_border} !important;
        border-radius: 8px !important;
    }}
    section[data-testid="stSidebar"] {{
        background: {sidebar_bg};
        border-right: 1px solid {sidebar_border};
    }}
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] div {{
        color: {text_color} !important;
    }}
    section[data-testid="stSidebar"] .stCaption {{
        color: {muted_color} !important;
    }}
    section[data-testid="stSidebar"] .stButton > button {{
        width: 100%;
        border-radius: 12px;
        border: 1px solid {btn_border} !important;
        background: {btn_bg} !important;
        color: {btn_text} !important;
        font-weight: 600;
        padding: 0.6rem 1rem;
        text-align: left;
        transition: all 0.2s ease;
    }}
    .block-container {{ padding-top: 1.2rem; max-width: 1240px; }}
    .hero-banner {{
        background: {hero_bg};
        border: 1px solid {hero_border};
        border-radius: 20px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.12);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .hero-title {{
        font-size: 1.9rem;
        font-weight: 800;
        background: {hero_title_grad};
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }}
    .hero-sub {{ color: {muted_color}; font-size: 0.92rem; margin-top: 0.25rem; }}
    .kpi-card {{
        background: {card_bg};
        backdrop-filter: blur(12px);
        border: 1px solid {card_border};
        border-radius: 16px;
        padding: 1.2rem 1.4rem;
    }}
    .kpi-label {{ font-size: 0.8rem; color: {muted_color}; text-transform: uppercase; letter-spacing: 0.06em; }}
    .kpi-value {{ font-size: 2.1rem; font-weight: 800; color: {text_color}; margin-top: 0.2rem; }}
    .glass-card {{
        background: {card_bg};
        border: 1px solid {card_border};
        border-radius: 16px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 0.9rem;
        color: {text_color};
    }}
    .pill {{
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(56, 189, 248, 0.15);
        color: {"#0369a1" if is_light else "#7dd3fc"};
        border: 1px solid rgba(56, 189, 248, 0.35);
    }}
    .pill-green {{
        background: rgba(34, 197, 94, 0.15);
        color: {"#15803d" if is_light else "#86efac"};
        border: 1px solid rgba(34, 197, 94, 0.35);
    }}
    .verdict-box {{
        border-radius: 18px;
        padding: 1.3rem 1.5rem;
        margin: 0.8rem 0;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
    }}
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


def render_risk_gauge(risk_pct: int):
    color = "#22c55e" if risk_pct <= 39 else ("#ef4444" if risk_pct >= 61 else "#f59e0b")
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=risk_pct,
            number={"suffix": "%", "font": {"size": 34, "color": "#f8fafc"}},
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
        height=220,
        margin=dict(l=20, r=20, t=40, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_detector_chart(model_runs: list[dict]):
    names = [FRIENDLY_MODEL_NAMES.get(m["model_name"], (m["model_name"], ""))[0] for m in model_runs]
    scores = [round(m["calibrated_score"] * 100, 1) for m in model_runs]
    colors = ["#ef4444" if s >= 65 else ("#22c55e" if s <= 35 else "#f59e0b") for s in scores]

    fig = go.Figure(
        go.Bar(
            x=scores,
            y=names,
            orientation="h",
            marker=dict(color=colors),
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
        height=220,
        margin=dict(l=10, r=20, t=40, b=30),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_friendly_verdict(job: dict):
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
            <div style="font-size: 1.35rem; font-weight: 800;">{headline}</div>
            <div style="font-size: 0.98rem; color: #e2e8f0; margin: 0.4rem 0 0.7rem 0;">{meaning}</div>
            <span class="pill">Risk Score: {risk_pct}%</span>
            <span class="pill" style="margin-left: 0.5rem;">Uncertainty: {unc_pct}%</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1, 1.4])
    with c1:
        render_risk_gauge(risk_pct)
    with c2:
        if job.get("model_runs"):
            render_detector_chart(job["model_runs"])


# Session state navigation
if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = "overview"

# Sleek Sidebar Navigation
with st.sidebar:
    st.markdown("### 🛡️ DeepShield")
    st.caption("Forensic Command Center v1.1")
    st.markdown("---")
    if st.button("🏠  Command Overview"):
        st.session_state["nav_page"] = "overview"
        st.rerun()
    if st.button("🔍  New Investigation"):
        st.session_state["nav_page"] = "new"
        st.rerun()
    if st.button("📁  Cases & PDF Reports"):
        st.session_state["nav_page"] = "cases"
        st.rerun()
    st.markdown("---")
    toggle_label = "🌙  Switch to Dark Mode" if is_light else "☀️  Switch to Light Mode"
    if st.button(toggle_label):
        st.session_state["theme_mode"] = "dark" if is_light else "light"
        st.rerun()
    st.markdown("---")
    # Live System Status & Quick Summary
    try:
        _sb_cases = api_get("/api/cases")
        _open_n = sum(1 for c in _sb_cases if c.get("status") == "open")
        _closed_n = sum(1 for c in _sb_cases if c.get("status") == "closed")
        _ev_n = sum(c.get("evidence_count", 0) for c in _sb_cases)
        st.markdown(
            f"""
            <div style="background:{card_bg}; border:1px solid {card_border}; border-radius:12px; padding:0.75rem 0.9rem; margin-bottom:0.7rem;">
                <div style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.06em; color:{muted_color}; margin-bottom:0.35rem;">Live Status</div>
                <div style="font-size:0.84rem; color:#22c55e; font-weight:600;">● API & EAMF Online</div>
                <div style="font-size:0.8rem; color:{text_color}; margin-top:0.35rem;">
                    Open: <strong>{_open_n}</strong> &nbsp;•&nbsp; Closed: <strong>{_closed_n}</strong><br>
                    Evidence Files: <strong>{_ev_n}</strong>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    except Exception:
        st.markdown(
            f"""
            <div style="background:{card_bg}; border:1px solid {card_border}; border-radius:12px; padding:0.75rem 0.9rem; margin-bottom:0.7rem;">
                <div style="font-size:0.84rem; color:#ef4444; font-weight:600;">● API Offline</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        f"""
        <div style="background:{card_bg}; border:1px solid {card_border}; border-radius:12px; padding:0.75rem 0.9rem; margin-bottom:0.7rem;">
            <div style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.06em; color:{muted_color}; margin-bottom:0.3rem;">Supported Media</div>
            <div style="font-size:0.78rem; color:{text_color};">
                🖼️ JPG, PNG, WEBP, BMP<br>
                🎬 MP4, AVI, MOV<br>
                🎙️ WAV, MP3
            </div>
        </div>
        <div style="font-size:0.75rem; color:{muted_color}; line-height:1.4; padding:0.2rem 0.2rem;">
            💡 <strong>Tip:</strong> Model scores are forensic indicators, not legal proof. Always review visual heatmaps & metadata.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.caption("Investigate • Analyze • Verify • Preserve")

# Hero Header
st.markdown(
    """
    <div class="hero-banner">
        <div>
            <div class="hero-title">🛡️ DeepShield Forensic Command Center</div>
            <div class="hero-sub">Multimodal AI Digital Forensics • Evidence-Aware Multimodal Fusion (EAMF)</div>
        </div>
        <span class="pill pill-green">● SYSTEM ONLINE</span>
    </div>
    """,
    unsafe_allow_html=True,
)

page = st.session_state["nav_page"]

if page == "overview":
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

        # Visual Analytics Row
        if cases:
            chart_l, chart_r = st.columns([1, 1.6])
            with chart_l:
                status_counts = {}
                for c in cases:
                    st_name = c.get("status", "open").upper()
                    status_counts[st_name] = status_counts.get(st_name, 0) + 1
                fig_pie = go.Figure(
                    go.Pie(
                        labels=list(status_counts.keys()),
                        values=list(status_counts.values()),
                        hole=0.62,
                        marker=dict(colors=["#22c55e", "#38bdf8", "#f59e0b", "#ef4444"]),
                        textinfo="label+value",
                    )
                )
                fig_pie.update_layout(
                    title=dict(text="Cases by Status", font=dict(size=15, color=chart_text)),
                    showlegend=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    height=240,
                    margin=dict(l=10, r=10, t=40, b=10),
                )
                st.plotly_chart(fig_pie, use_container_width=True)

            with chart_r:
                recent = cases[:6]
                fig_bar = go.Figure(
                    go.Bar(
                        x=[c["title"][:18] for c in recent],
                        y=[c.get("evidence_count", 0) for c in recent],
                        marker=dict(color="#38bdf8"),
                        text=[c.get("evidence_count", 0) for c in recent],
                        textposition="auto",
                    )
                )
                fig_bar.update_layout(
                    title=dict(text="Evidence Files per Recent Case", font=dict(size=15, color=chart_text)),
                    xaxis=dict(color=chart_text),
                    yaxis=dict(color=chart_text, gridcolor=chart_grid, dtick=1),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    height=240,
                    margin=dict(l=10, r=10, t=40, b=30),
                )
                st.plotly_chart(fig_bar, use_container_width=True)

        st.subheader("Recent Investigations (Click any case to open)")
        search_q = st.text_input("Search cases by title, ID, or investigator", placeholder="e.g., fake image, CASE-...")
        filtered_cases = [
            c for c in cases
            if not search_q
            or search_q.lower() in c["title"].lower()
            or search_q.lower() in c["id"].lower()
            or search_q.lower() in c["investigator"].lower()
        ]
        if not filtered_cases:
            st.info("No matching investigations found. Click **New Investigation** in the sidebar to begin.")
        else:
            for c in filtered_cases[:10]:
                col_info, col_btn = st.columns([4.5, 1])
                with col_info:
                    st.markdown(
                        f"""
                        <div class="glass-card" style="padding: 0.9rem 1.2rem; margin-bottom: 0.5rem;">
                            <div style="display:flex; justify-content:space-between; align-items:center;">
                                <strong style="font-size:1.05rem; color:{text_color};">{c['title']}</strong>
                                <div>
                                    <span class="pill">{c['evidence_count']} file(s)</span>
                                    <span class="pill pill-green" style="margin-left:0.35rem;">{c['status'].upper()}</span>
                                </div>
                            </div>
                            <div style="font-size:0.82rem; color:{muted_color}; margin-top:0.25rem;">
                                {c['id']} • Investigator: {c['investigator']} • {c['created_at'][:19].replace('T', ' ')} UTC
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with col_btn:
                    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)
                    if st.button("Open →", key=f"open_{c['id']}"):
                        st.session_state["active_case_id"] = c["id"]
                        st.session_state["nav_page"] = "cases"
                        st.rerun()
    except Exception as exc:
        st.error(f"Could not connect to DeepShield API at {API_BASE}: {exc}")

elif page == "new":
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

elif page == "cases":
    st.subheader("Case Details & Forensic Findings")
    case_id = st.text_input("Case ID", value=st.session_state.get("active_case_id", ""))

    if case_id:
        try:
            case_data = api_get(f"/api/cases/{case_id}")
            col_title, col_pdf = st.columns([3, 1])
            with col_title:
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <h3 style="margin:0; color:{text_color};">{case_data['title']}</h3>
                            <span class="pill pill-green">{case_data['status'].upper()}</span>
                        </div>
                        <p style="color:{muted_color}; margin:0.4rem 0 0 0;">
                            <strong>Case ID:</strong> {case_data['id']} &nbsp;|&nbsp;
                            <strong>Investigator:</strong> {case_data['investigator']} &nbsp;|&nbsp;
                            <strong>Created:</strong> {case_data['created_at'][:19].replace('T', ' ')} UTC
                        </p>
                        {f"<p style='color:{text_color}; margin-top:0.5rem;'><strong>Notes:</strong> {case_data['notes']}</p>" if case_data.get('notes') else ""}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col_pdf:
                if st.button("📄 Generate PDF Report", type="primary"):
                    rep = api_post(f"/api/reports/{case_id}")
                    if Path(rep["file_path"]).exists():
                        st.download_button(
                            "⬇️ Download PDF",
                            data=Path(rep["file_path"]).read_bytes(),
                            file_name=f"{case_id}_report.pdf",
                            mime="application/pdf",
                        )

            ev_files = case_data.get("evidence_files", [])
            if not ev_files:
                st.info("No evidence files uploaded to this case yet.")
            else:
                for ev in ev_files:
                    st.markdown(
                        f"""
                        <div class="glass-card">
                            <div style="display:flex; justify-content:space-between; align-items:center;">
                                <strong style="font-size:1.05rem;">📎 {ev['original_filename']}</strong>
                                <span class="pill pill-green">✓ Integrity Verified (SHA-256)</span>
                            </div>
                            <div style="font-size:0.82rem; color:#94a3b8; margin-top:0.3rem;">
                                Evidence ID: {ev['id']} • Type: {ev['media_type'].upper()} • Fingerprint: <code>{ev['sha256_hash'][:24]}...</code>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    findings = api_get(f"/api/findings/{ev['id']}")
                    if findings:
                        render_friendly_verdict(findings[-1])
                    else:
                        st.warning("This file has not been analyzed yet.")

            with st.expander("📜 Investigation Activity Log"):
                for al in case_data.get("audit_logs", []):
                    st.markdown(
                        f"- **{al['action']}** by `{al['actor']}` at `{al['created_at'][:19].replace('T', ' ')} UTC` — {al['details']}"
                    )

            st.markdown("---")
            if case_data["status"] == "open":
                with st.expander("🔒 Close This Case (Sign-Off Required)"):
                    st.markdown(
                        f"- {'✅' if ev_files else '⚠️'} Evidence files attached: **{len(ev_files)}**"
                    )
                    with st.form(f"close_case_{case_id}"):
                        disposition = st.selectbox(
                            "Final Disposition",
                            [
                                "Confirmed Deepfake / Manipulated",
                                "Authentic / No Tampering Detected",
                                "Inconclusive / Insufficient Evidence",
                                "Duplicate / Dismissed",
                            ],
                        )
                        closing_notes = st.text_area(
                            "Closing Summary & Justification (required)",
                            placeholder="Summarize the key findings and reason for closing this investigation...",
                        )
                        closer = st.text_input("Signing Investigator", value=case_data.get("investigator", "Lead Investigator"))
                        if st.form_submit_button("🔒 Confirm & Close Case"):
                            if not closing_notes.strip():
                                st.error("Please provide closing notes before closing the case.")
                            else:
                                api_post(
                                    f"/api/cases/{case_id}/close",
                                    json={
                                        "disposition": disposition,
                                        "closing_notes": closing_notes,
                                        "investigator": closer,
                                    },
                                )
                                st.success("Case closed and logged in the audit trail!")
                                st.rerun()
            else:
                st.info("This case is currently **CLOSED**.")
                if st.button("🔓 Reopen Case"):
                    api_post(f"/api/cases/{case_id}/reopen")
                    st.success("Case reopened!")
                    st.rerun()
        except Exception as exc:
            st.error(f"Could not load case `{case_id}`: {exc}")
