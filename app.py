"""
app.py
Main Streamlit application — Resume Analyzer powered by AutoGen multi-agent system.

Run with:
    streamlit run app.py
"""

import os
import re

import streamlit as st
from dotenv import load_dotenv

from tools.resume_parser import extract_text
from utils.runner import run_all_agents

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_dotenv()

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    .score-box {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        border-radius: 16px;
        padding: 30px;
        text-align: center;
        border: 2px solid #0f3460;
        margin-bottom: 20px;
    }
    .score-number {
        font-size: 72px;
        font-weight: 900;
        background: linear-gradient(90deg, #e94560, #0f3460);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .score-label {
        font-size: 18px;
        color: #a0aec0;
        margin-top: -10px;
    }
    .stTabs [data-baseweb="tab"] {
        font-size: 16px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Read API key silently from .env ─────────────────────────────────────────
api_key = os.getenv("OPENROUTER_API_KEY", "")

# ── Sidebar — info only ───────────────────────────────────────────────────────
with st.sidebar:
    st.title("ℹ️ About")
    st.markdown("---")
    st.markdown(
        """
        **Model**  
        `arcee-ai/trinity-large-preview:free`  
        *(free tier via OpenRouter)*

        **Framework**  
        AutoGen agentchat v0.7.5
        """
    )
    st.markdown("---")
    st.markdown(
        "**Agent Pipeline:**\n"
        "1. 🔍 ATS Scorer\n"
        "2. 📝 Feedback Advisor\n"
        "3. 🎯 Internship Advisor"
    )
    st.markdown("---")
    st.caption("API key loaded from `.env` file.")

# ── Main Area ─────────────────────────────────────────────────────────────────
st.title("📄 AI Resume Analyzer")
st.markdown(
    "Upload your resume for an **ATS score**, feedback, and internship recommendations. "
    "Paste a job description for a **JD-matched ATS score** (optional)."
)

col_upload, col_location = st.columns([2, 1])
with col_upload:
    uploaded_file = st.file_uploader(
        "Upload your Resume (PDF or DOCX)",
        type=["pdf", "docx"],
        help="Supported formats: PDF, DOCX",
    )
with col_location:
    location = st.text_input(
        "📍 Preferred Internship Location *(optional)*",
        placeholder="e.g., Mumbai, India",
        value="",
    )

job_description = st.text_area(
    "📋 Job Description *(optional — paste for JD-matched ATS score)*",
    placeholder="Paste the full job description here to get a targeted ATS score based on keyword match...",
    height=160,
)

analyze_btn = st.button("🚀 Analyze Resume", use_container_width=True, type="primary")

if analyze_btn:
    if not uploaded_file:
        st.error("Please upload a resume file first.")
        st.stop()
    if not api_key.strip():
        st.error("OpenRouter API key not found. Add it to `.env` as `OPENROUTER_API_KEY=...`")
        st.stop()

    # Parse resume
    with st.spinner("📖 Reading your resume..."):
        file_bytes = uploaded_file.read()
        resume_text = extract_text(file_bytes, uploaded_file.name)

    if resume_text.startswith("Unsupported"):
        st.error(resume_text)
        st.stop()
    if len(resume_text.strip()) < 100:
        st.warning("Extracted text is very short — make sure the PDF is not image-based/scanned.")

    with st.expander("📋 View Extracted Resume Text", expanded=False):
        st.text(resume_text)

    st.markdown("---")

    jd_text = job_description.strip()
    spinner_msg = (
        "🤖 Running AI agents — ATS + Internship in parallel, then Feedback..."
    )

    try:
        with st.spinner(spinner_msg):
            ats_result, feedback_result, internship_result = run_all_agents(
                resume_text=resume_text,
                location=location.strip(),
                api_key=api_key.strip(),
                job_description=jd_text,
            )
    except Exception as e:
        st.error(f"An error occurred: {e}")
        st.exception(e)
        st.stop()

    st.session_state.update({
        "ats_result": ats_result,
        "feedback_result": feedback_result,
        "internship_result": internship_result,
        "resume_name": uploaded_file.name,
        "has_jd": bool(jd_text),
    })

# ── Display Results ───────────────────────────────────────────────────────────
if "ats_result" in st.session_state:
    ats_text = st.session_state["ats_result"]
    feedback_text = st.session_state["feedback_result"]
    internship_text = st.session_state["internship_result"]

    st.markdown("---")
    st.success(f"✅ Analysis complete for: **{st.session_state.get('resume_name', 'resume')}**")

    # ATS score box
    score_match = re.search(r"ATS Score[:\s]+(\d+)\s*/\s*100", ats_text, re.IGNORECASE)
    score_num = int(score_match.group(1)) if score_match else None
    has_jd = st.session_state.get("has_jd", False)
    if score_num is not None:
        color = "#38a169" if score_num >= 80 else ("#d69e2e" if score_num >= 60 else "#e53e3e")
        score_label = "JD-Matched ATS Score" if has_jd else "ATS Compatibility Score"
        st.markdown(
            f"""
            <div class="score-box">
                <div class="score-number" style="-webkit-text-fill-color:{color};">
                    {score_num}<span style="font-size:32px;color:#a0aec0;">/100</span>
                </div>
                <div class="score-label">{score_label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    tab1, tab2, tab3 = st.tabs(
        ["🔍 ATS Score & Breakdown", "📝 Feedback & Suggestions", "🌐 Internship Matches"]
    )
    with tab1:
        st.markdown(ats_text)
    with tab2:
        st.markdown(feedback_text)
    with tab3:
        st.markdown(internship_text)

    st.markdown("---")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.download_button("⬇️ Download ATS Report", ats_text,
                           file_name="ats_report.md", mime="text/markdown")
    with c2:
        st.download_button("⬇️ Download Feedback", feedback_text,
                           file_name="resume_feedback.md", mime="text/markdown")
    with c3:
        st.download_button("⬇️ Download Internships", internship_text,
                           file_name="internship_matches.md", mime="text/markdown")
