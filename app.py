"""
app.py — JobFit AI  |  Streamlit single-page application
"""

from __future__ import annotations
import os
import time
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────────────────────────────────────
# Page config (must be first Streamlit call)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="JobFit AI — Career Match Engine",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────────
# Custom CSS — dark glassmorphism theme
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Outfit:wght@400;600;700;800&display=swap');

/* ── Root & Background ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: linear-gradient(135deg, #0a0a1a 0%, #0d1b2e 40%, #0a1628 100%);
    min-height: 100vh;
}

/* ── Hero header ── */
.hero {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
}
.hero-badge {
    display: inline-block;
    background: linear-gradient(90deg, #6366f1, #8b5cf6);
    color: white;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 0.3rem 0.9rem;
    border-radius: 100px;
    margin-bottom: 1rem;
}
.hero h1 {
    font-family: 'Outfit', sans-serif;
    font-size: clamp(2.2rem, 5vw, 3.4rem);
    font-weight: 800;
    background: linear-gradient(135deg, #e2e8f0, #a5b4fc, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 0.6rem;
    line-height: 1.15;
}
.hero p {
    color: #94a3b8;
    font-size: 1.05rem;
    max-width: 560px;
    margin: 0 auto;
    line-height: 1.6;
}

/* ── Glass cards ── */
.glass-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 1.8rem;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    margin-bottom: 1.2rem;
    transition: border-color 0.3s;
}
.glass-card:hover {
    border-color: rgba(99,102,241,0.3);
}

/* ── Section labels ── */
.section-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6366f1;
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}

/* ── Fit Score ring ── */
.score-container {
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    padding: 1rem 0;
}
.score-ring {
    position: relative;
    width: 140px;
    height: 140px;
    margin-bottom: 0.75rem;
}
.score-ring svg { transform: rotate(-90deg); }
.score-ring-text {
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
}
.score-number {
    font-family: 'Outfit', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    color: white;
    line-height: 1;
}
.score-label { font-size: 0.7rem; color: #94a3b8; font-weight: 500; letter-spacing: 0.05em; }

/* ── Skill chips ── */
.chip-container { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-top: 0.5rem; }
.chip {
    padding: 0.3rem 0.75rem;
    border-radius: 100px;
    font-size: 0.78rem;
    font-weight: 500;
    white-space: nowrap;
}
.chip-match { background: rgba(34,197,94,0.15); color: #86efac; border: 1px solid rgba(34,197,94,0.25); }
.chip-gap-critical { background: rgba(239,68,68,0.15); color: #fca5a5; border: 1px solid rgba(239,68,68,0.25); }
.chip-gap-important { background: rgba(234,179,8,0.15); color: #fde68a; border: 1px solid rgba(234,179,8,0.25); }
.chip-gap-nice { background: rgba(99,102,241,0.12); color: #a5b4fc; border: 1px solid rgba(99,102,241,0.2); }

/* ── Agent status pills ── */
.agent-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 100px;
    padding: 0.35rem 0.85rem;
    font-size: 0.78rem;
    color: #cbd5e1;
    margin: 0.2rem;
}
.dot-run { width:8px; height:8px; border-radius:50%; background:#6366f1; animation: pulse 1s infinite; }
.dot-done { width:8px; height:8px; border-radius:50%; background:#22c55e; }
.dot-wait { width:8px; height:8px; border-radius:50%; background:#475569; }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }

/* ── Cover letter area ── */
.cover-letter-box {
    background: rgba(99,102,241,0.07);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    color: #e2e8f0;
    font-size: 0.9rem;
    line-height: 1.8;
    white-space: pre-wrap;
    font-family: 'Inter', sans-serif;
}

/* ── Match confidence badges ── */
.conf-high { color: #86efac; font-weight: 600; }
.conf-medium { color: #fde68a; font-weight: 600; }
.conf-low { color: #fca5a5; font-weight: 600; }

/* ── Gap item cards ── */
.gap-item {
    background: rgba(255,255,255,0.03);
    border-left: 3px solid;
    border-radius: 0 10px 10px 0;
    padding: 0.75rem 1rem;
    margin-bottom: 0.6rem;
}
.gap-critical { border-color: #ef4444; }
.gap-important { border-color: #eab308; }
.gap-nice { border-color: #6366f1; }
.gap-skill { font-weight: 600; color: #e2e8f0; font-size: 0.9rem; }
.gap-advice { color: #94a3b8; font-size: 0.82rem; margin-top: 0.2rem; }

/* ── Streamlit element overrides ── */
.stFileUploader > div {
    background: rgba(255,255,255,0.03) !important;
    border: 1.5px dashed rgba(99,102,241,0.4) !important;
    border-radius: 14px !important;
    transition: border-color 0.3s !important;
}
.stFileUploader > div:hover {
    border-color: rgba(99,102,241,0.7) !important;
}
.stTextArea textarea, .stTextInput input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 2px rgba(99,102,241,0.2) !important;
}
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.75rem 2rem !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    width: 100% !important;
    transition: all 0.2s !important;
    font-family: 'Inter', sans-serif !important;
    letter-spacing: 0.01em !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 25px rgba(99,102,241,0.4) !important;
}
div[data-testid="stExpander"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
}
.stProgress > div > div > div {
    background: linear-gradient(90deg, #6366f1, #8b5cf6) !important;
    border-radius: 100px !important;
}
hr { border-color: rgba(255,255,255,0.07) !important; }

/* ── Tab overrides ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03) !important;
    border-radius: 12px !important;
    padding: 4px !important;
    gap: 4px !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    color: #94a3b8 !important;
    font-weight: 500 !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Hero
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-badge">⚡ Powered by LangGraph + GPT-4o</div>
    <h1>JobFit AI</h1>
    <p>Upload your resume, drop in a job posting URL, and get a precise semantic match analysis — fit score, skill gaps, and a tailored cover letter in under 45 seconds.</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def score_color(score: int) -> str:
    if score >= 75: return "#22c55e"
    if score >= 50: return "#eab308"
    return "#ef4444"

def score_label(score: int) -> str:
    if score >= 80: return "Excellent Match"
    if score >= 65: return "Strong Match"
    if score >= 50: return "Moderate Match"
    if score >= 35: return "Partial Match"
    return "Low Match"

def render_score_ring(score: int):
    color = score_color(score)
    circumference = 2 * 3.14159 * 52
    dash = (score / 100) * circumference
    gap = circumference - dash
    st.markdown(f"""
    <div class="score-container">
        <div class="score-ring">
            <svg width="140" height="140" viewBox="0 0 140 140">
                <circle cx="70" cy="70" r="52" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="12"/>
                <circle cx="70" cy="70" r="52" fill="none" stroke="{color}"
                    stroke-width="12" stroke-linecap="round"
                    stroke-dasharray="{dash:.1f} {gap:.1f}"/>
            </svg>
            <div class="score-ring-text">
                <div class="score-number">{score}%</div>
                <div class="score-label">FIT SCORE</div>
            </div>
        </div>
        <div style="font-size:1rem;font-weight:600;color:{color};">{score_label(score)}</div>
    </div>
    """, unsafe_allow_html=True)

def render_agent_pipeline(stage: str):
    """stage: idle | extracting | scraping | matching | done"""
    stages = {
        "idle":       ("wait", "wait", "wait"),
        "extracting": ("run",  "wait", "wait"),
        "scraping":   ("done", "run",  "wait"),
        "matching":   ("done", "done", "run"),
        "done":       ("done", "done", "done"),
    }
    s = stages.get(stage, stages["idle"])
    icons = {"run": "dot-run", "done": "dot-done", "wait": "dot-wait"}
    labels = ["🧠 Profile Extractor", "🌐 Job Scraper", "🔗 Matcher & Analyst"]
    pills = "".join(
        f'<span class="agent-pill"><span class="{icons[s[i]]}"></span>{labels[i]}</span>'
        for i in range(3)
    )
    st.markdown(f'<div style="text-align:center;margin:0.5rem 0;">{pills}</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Input Section
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("---")
col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown('<div class="section-label">📄 Resume Upload</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drop your resume here",
        type=["pdf", "docx"],
        help="Supports PDF and DOCX formats",
        label_visibility="collapsed",
    )
    if uploaded_file:
        st.markdown(
            f'<div style="color:#86efac;font-size:0.82rem;margin-top:0.5rem;">✅ Loaded: <b>{uploaded_file.name}</b> ({uploaded_file.size / 1024:.1f} KB)</div>',
            unsafe_allow_html=True
        )

with col_right:
    st.markdown('<div class="section-label">🔗 Job Posting</div>', unsafe_allow_html=True)
    job_url = st.text_input(
        "Job URL",
        placeholder="https://linkedin.com/jobs/view/... or Indeed URL",
        label_visibility="collapsed",
    )
    st.markdown('<div style="color:#475569;font-size:0.78rem;text-align:center;margin:0.4rem 0;">— or paste job description below —</div>', unsafe_allow_html=True)
    job_text_paste = st.text_area(
        "Paste Job Description",
        placeholder="Paste the full job description here if you can't provide a URL...",
        height=130,
        label_visibility="collapsed",
    )

# ─────────────────────────────────────────────────────────────────────────────
# API Key check helper
# ─────────────────────────────────────────────────────────────────────────────
def check_api_keys() -> str | None:
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    if provider in ("google", "gemini"):
        key = os.getenv("GOOGLE_API_KEY", "")
        if not key or key.startswith("AQ.Ab8RN"):
            pass  # key is set, skip placeholder check
        if not key:
            return "GOOGLE_API_KEY is not configured. Please set it in your .env file."
    elif provider == "anthropic":
        key = os.getenv("ANTHROPIC_API_KEY", "")
        if not key or key.startswith("sk-ant-your"):
            return "ANTHROPIC_API_KEY is not configured. Please set it in your .env file."
    else:
        key = os.getenv("OPENAI_API_KEY", "")
        if not key or key.startswith("sk-your"):
            return "OPENAI_API_KEY is not configured. Please set it in your .env file."
    return None

# ─────────────────────────────────────────────────────────────────────────────
# Analyse Button
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("<br/>", unsafe_allow_html=True)
_, btn_col, _ = st.columns([1, 2, 1])
with btn_col:
    analyse_clicked = st.button("🎯  Analyse My Fit", use_container_width=True)

# ─────────────────────────────────────────────────────────────────────────────
# Pipeline Execution
# ─────────────────────────────────────────────────────────────────────────────
if analyse_clicked:
    api_err = check_api_keys()
    if api_err:
        st.error(f"🔑 **Configuration Error** — {api_err}")
        st.stop()

    if not uploaded_file:
        st.error("Please upload your resume (PDF or DOCX).")
        st.stop()

    if not job_url.strip() and not job_text_paste.strip():
        st.error("Please provide a Job URL or paste the job description.")
        st.stop()

    st.markdown("---")
    st.markdown('<div style="text-align:center;color:#94a3b8;font-size:0.85rem;margin-bottom:0.5rem;">Running multi-agent pipeline…</div>', unsafe_allow_html=True)

    # Agent status display
    status_placeholder = st.empty()

    # Progress bar
    progress_bar = st.progress(0)

    start_time = time.time()

    try:
        # Step 1 — Parse resume
        status_placeholder.empty()
        with status_placeholder.container():
            render_agent_pipeline("extracting")

        from utils.resume_parser import extract_resume_text
        resume_text = extract_resume_text(uploaded_file.getvalue(), uploaded_file.name)
        progress_bar.progress(15)

        # Step 2 — Run pipeline
        from graph import run_pipeline

        # We simulate staged progress since the pipeline runs synchronously
        status_placeholder.empty()
        with status_placeholder.container():
            render_agent_pipeline("extracting")
        progress_bar.progress(25)

        # Actually run (blocking)
        # We use a spinner for UX while it runs
        with st.spinner(""):
            result = run_pipeline(
                resume_text=resume_text,
                job_url=job_url.strip(),
                job_text_override=job_text_paste.strip(),
            )

        elapsed = time.time() - start_time
        progress_bar.progress(100)

        status_placeholder.empty()
        with status_placeholder.container():
            render_agent_pipeline("done")

        # ── Error from pipeline ──
        if result.error:
            st.error(f"**Pipeline Error:** {result.error}")
            if "paste" in result.error.lower() or "scrape" in result.error.lower():
                st.info("💡 Tip: Try pasting the job description directly into the text area below the URL field.")
            st.stop()

        # ── Null safety — catch any silent failures not caught by error field ──
        report = result.fit_report
        profile = result.resume_profile
        job = result.job_description

        if report is None:
            st.error("**Analysis Failed:** The Matcher Agent did not return a report. This usually means the LLM response was malformed. Please try again.")
            if profile:
                with st.expander("🔍 Extracted Resume Profile (for debugging)"):
                    st.json(profile.model_dump())
            if job:
                with st.expander("🔍 Scraped Job Description (for debugging)"):
                    st.json(job.model_dump())
            st.stop()

        if job is None:
            st.error("**Job Scraping Failed:** Could not extract the job description. Please paste the job text manually.")
            st.stop()

        if profile is None:
            st.error("**Resume Parsing Failed:** Could not extract your resume. Please check the file and try again.")
            st.stop()

        # ─────────────────────────────────────────────────────────────────────
        # Results
        # ─────────────────────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown(f'<div style="text-align:right;color:#475569;font-size:0.78rem;">Analysis completed in {elapsed:.1f}s</div>', unsafe_allow_html=True)

        # Top row: Score + Summary
        score_col, summary_col = st.columns([1, 2], gap="large")

        with score_col:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            render_score_ring(report.fit_score)
            # Scrape method badge
            method_colors = {"firecrawl": "#22c55e", "beautifulsoup": "#eab308", "manual": "#6366f1"}
            method_label = {"firecrawl": "Firecrawl", "beautifulsoup": "BeautifulSoup fallback", "manual": "Manual input"}.get(result.scrape_method, "—")
            st.markdown(
                f'<div style="text-align:center;font-size:0.72rem;color:{method_colors.get(result.scrape_method,"#475569")};margin-top:0.5rem;">🌐 Scraped via {method_label}</div>',
                unsafe_allow_html=True
            )
            st.markdown('</div>', unsafe_allow_html=True)

        with summary_col:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="section-label">🏢 Analysing For</div>', unsafe_allow_html=True)
            st.markdown(f'<div style="font-size:1.2rem;font-weight:700;color:#e2e8f0;">{job.job_title}</div>', unsafe_allow_html=True)
            st.markdown(f'<div style="color:#94a3b8;font-size:0.88rem;margin-bottom:1rem;">{job.company} {("· " + job.location) if job.location else ""}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="section-label">📊 Executive Summary</div>', unsafe_allow_html=True)
            st.markdown(f'<div style="color:#cbd5e1;line-height:1.7;font-size:0.92rem;">{report.fit_summary}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<br/>", unsafe_allow_html=True)

        # Tabs: Matched Skills | Gap Analysis | Cover Letter | Profile Debug
        tab1, tab2, tab3, tab4 = st.tabs([
            "✅  Matched Skills",
            "⚠️  Gap Analysis",
            "✉️  Cover Letter",
            "🧬  Resume Profile",
        ])

        # ── Tab 1: Matched Skills ──
        with tab1:
            if not report.matched_skills:
                st.info("No matched skills were identified.")
            else:
                st.markdown(f'<div style="color:#94a3b8;font-size:0.85rem;margin-bottom:1rem;">{len(report.matched_skills)} requirements matched from the job posting</div>', unsafe_allow_html=True)
                for m in report.matched_skills:
                    conf_class = f"conf-{m.match_confidence.lower()}"
                    st.markdown(f"""
                    <div class="glass-card" style="padding:1rem 1.2rem;margin-bottom:0.6rem;">
                        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;">
                            <div>
                                <div style="font-weight:600;color:#e2e8f0;font-size:0.9rem;">📌 {m.requirement}</div>
                                <div style="color:#94a3b8;font-size:0.82rem;margin-top:0.3rem;">→ {m.candidate_evidence}</div>
                            </div>
                            <span class="{conf_class}" style="font-size:0.75rem;white-space:nowrap;">{m.match_confidence.upper()}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        # ── Tab 2: Gap Analysis ──
        with tab2:
            if not report.gap_analysis:
                st.success("🎉 No critical skill gaps found! You appear to meet all mandatory requirements.")
            else:
                critical = [g for g in report.gap_analysis if g.importance.lower() == "critical"]
                important = [g for g in report.gap_analysis if g.importance.lower() == "important"]
                nice = [g for g in report.gap_analysis if g.importance.lower() == "nice-to-have"]

                col_c, col_i, col_n = st.columns(3)
                with col_c:
                    st.markdown(f'<div style="text-align:center;color:#fca5a5;font-size:1.6rem;font-weight:700;">{len(critical)}</div><div style="text-align:center;color:#94a3b8;font-size:0.78rem;">Critical</div>', unsafe_allow_html=True)
                with col_i:
                    st.markdown(f'<div style="text-align:center;color:#fde68a;font-size:1.6rem;font-weight:700;">{len(important)}</div><div style="text-align:center;color:#94a3b8;font-size:0.78rem;">Important</div>', unsafe_allow_html=True)
                with col_n:
                    st.markdown(f'<div style="text-align:center;color:#a5b4fc;font-size:1.6rem;font-weight:700;">{len(nice)}</div><div style="text-align:center;color:#94a3b8;font-size:0.78rem;">Nice-to-have</div>', unsafe_allow_html=True)

                st.markdown("<br/>", unsafe_allow_html=True)

                for g in report.gap_analysis:
                    imp = g.importance.lower()
                    css_class = "gap-critical" if imp == "critical" else ("gap-important" if imp == "important" else "gap-nice")
                    badge_color = "#fca5a5" if imp == "critical" else ("#fde68a" if imp == "important" else "#a5b4fc")
                    st.markdown(f"""
                    <div class="gap-item {css_class}">
                        <div style="display:flex;align-items:center;gap:0.5rem;">
                            <span class="gap-skill">{g.missing_skill}</span>
                            <span style="font-size:0.68rem;color:{badge_color};background:rgba(255,255,255,0.05);padding:0.15rem 0.5rem;border-radius:100px;">{g.importance.upper()}</span>
                        </div>
                        <div class="gap-advice">💡 {g.suggested_action}</div>
                    </div>
                    """, unsafe_allow_html=True)

                if report.recommended_projects_to_highlight:
                    st.markdown("<br/>", unsafe_allow_html=True)
                    st.markdown('<div class="section-label">⭐ Projects to Highlight in Application</div>', unsafe_allow_html=True)
                    st.markdown('<div class="chip-container">' + "".join(
                        f'<span class="chip chip-match">{p}</span>' for p in report.recommended_projects_to_highlight
                    ) + '</div>', unsafe_allow_html=True)

        # ── Tab 3: Cover Letter ──
        with tab3:
            st.markdown('<div class="section-label" style="margin-bottom:0.8rem;">✉️ Tailored Cover Letter Draft</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="cover-letter-box">{report.cover_letter_draft}</div>', unsafe_allow_html=True)
            st.markdown("<br/>", unsafe_allow_html=True)
            st.download_button(
                label="📥  Download Cover Letter (.txt)",
                data=report.cover_letter_draft,
                file_name=f"cover_letter_{job.company.replace(' ','_')}.txt",
                mime="text/plain",
            )

        # ── Tab 4: Resume Profile (debug view) ──
        with tab4:
            if profile:
                st.markdown('<div class="section-label">👤 Extracted Profile</div>', unsafe_allow_html=True)
                if profile.full_name:
                    st.markdown(f'<div style="font-size:1.1rem;font-weight:700;color:#e2e8f0;">{profile.full_name}</div>', unsafe_allow_html=True)
                if profile.email or profile.phone:
                    st.markdown(f'<div style="color:#94a3b8;font-size:0.85rem;">{profile.email or ""} {(" · " + profile.phone) if profile.phone else ""}</div>', unsafe_allow_html=True)

                st.markdown("<br/>", unsafe_allow_html=True)
                st.markdown('<div class="section-label">🛠️ All Skills</div>', unsafe_allow_html=True)

                cats = {
                    "Frontend": profile.skills.frontend,
                    "Backend": profile.skills.backend,
                    "Databases": profile.skills.databases,
                    "DevOps/Cloud": profile.skills.devops_cloud,
                    "Languages": profile.skills.languages,
                    "Tools & Other": profile.skills.tools_other,
                }
                for cat, items in cats.items():
                    if items:
                        st.markdown(f'<div style="color:#6366f1;font-size:0.78rem;font-weight:600;margin:0.6rem 0 0.3rem;">{cat}</div>', unsafe_allow_html=True)
                        st.markdown('<div class="chip-container">' + "".join(
                            f'<span class="chip chip-gap-nice">{s}</span>' for s in items
                        ) + '</div>', unsafe_allow_html=True)

                if profile.education:
                    st.markdown("<br/>", unsafe_allow_html=True)
                    st.markdown('<div class="section-label">🎓 Education</div>', unsafe_allow_html=True)
                    for e in profile.education:
                        st.markdown(f'<div style="color:#e2e8f0;font-weight:600;">{e.degree}</div><div style="color:#94a3b8;font-size:0.85rem;">{e.institution} {("· " + e.graduation_year) if e.graduation_year else ""}</div>', unsafe_allow_html=True)

                st.markdown("<br/>", unsafe_allow_html=True)
                with st.expander("🔍 Raw JSON Profile"):
                    st.json(profile.model_dump())

    except Exception as e:
        progress_bar.progress(100)
        status_placeholder.empty()
        st.error(f"**Unexpected error:** {str(e)}")
        st.exception(e)

# ─────────────────────────────────────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;color:#1e293b;font-size:0.75rem;padding:3rem 0 1rem;">
    JobFit AI · LangGraph Multi-Agent Pipeline · Local Application
</div>
""", unsafe_allow_html=True)
