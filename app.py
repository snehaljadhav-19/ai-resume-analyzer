import streamlit as st
from resume_parser import extract_text_from_pdf
from skills_extractor import extract_skills
from ats_score import calculate_ats_score, get_performance_metrics
from gemini_helper import analyze_resume as _analyze_resume

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

@st.cache_data(show_spinner=False)
def analyze_resume(resume_text):
    return _analyze_resume(resume_text)

st.markdown("""
<style>
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1100px; }

    .main-header {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 8px 30px rgba(99, 102, 241, 0.25);
    }
    .main-header h1 { color: white; font-size: 2.4rem; margin: 0; font-weight: 800; }
    .main-header p { color: #ede9fe; margin-top: 0.6rem; font-size: 1.05rem; }

    .card {
        background: #1a1a27;
        border: 1px solid #2d2d3f;
        border-radius: 16px;
        padding: 1.6rem;
        margin-bottom: 1.2rem;
    }
    .card h3 { margin-top: 0; }

    .skill-pill, .missing-pill {
        display: inline-block;
        padding: 0.35rem 1rem;
        border-radius: 999px;
        margin: 0.25rem;
        font-size: 0.85rem;
        font-weight: 600;
        color: white;
    }
    .skill-pill { background: linear-gradient(135deg, #6366f1, #8b5cf6); }
    .missing-pill { background: linear-gradient(135deg, #ef4444, #f87171); }

    .score-circle {
        text-align: center;
        padding: 2rem;
        border-radius: 18px;
        background: linear-gradient(135deg, #1a1a27, #232336);
        border: 1px solid #2d2d3f;
        margin-bottom: 1.2rem;
    }
    .score-num {
        font-size: 3.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #6366f1, #a855f7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .score-label { color: #9ca3af; font-size: 0.95rem; letter-spacing: 0.5px; }

    div[data-testid="stTextArea"] textarea {
        height: 160px !important;
        resize: none !important;
        overflow-y: auto !important;
        border-radius: 12px !important;
    }

    div[data-testid="stFileUploader"] {
        border-radius: 12px;
    }

    .stButton button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.7rem 0 !important;
    }

    hr { border-color: #2d2d3f !important; margin: 1.8rem 0 !important; }

    .footer-note {
        text-align: center;
        color: #6b7280;
        font-size: 0.8rem;
        margin-top: 2.5rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>📄 AI Resume Analyzer</h1>
    <p>Upload your resume for instant scoring, skill gap analysis, and AI-powered suggestions</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("ℹ️ How it works")
    st.write("1. Upload your resume (PDF)")
    st.write("2. Optionally paste a job description")
    st.write("3. Get your full analysis report")

    st.divider()
    st.header("🔒 Privacy & Disclaimer")
    st.caption(
        "Your resume text is sent to Google's Gemini API for analysis and is not "
        "stored by this application. This tool is for informational and educational "
        "purposes only — it does not guarantee compatibility with any real-world "
        "ATS system or job outcome. Use of AI suggestions is at your own discretion."
    )

col1, col2 = st.columns([1, 1], gap="large")
with col1:
    uploaded_file = st.file_uploader("📤 Upload your resume (PDF)", type=["pdf"])
    job_description = st.text_area(
        "💼 Paste the Job Description (optional)",
        height=160,
        placeholder="Paste the job description here to get an ATS match score against it..."
    )

if uploaded_file:
    with st.spinner("Extracting resume text..."):
        resume_text = extract_text_from_pdf(uploaded_file)
    resume_skills = extract_skills(resume_text)
    metrics = get_performance_metrics(resume_text, resume_skills)

    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### 🧠 Extracted Skills")
        if resume_skills:
            st.markdown("".join([f'<span class="skill-pill">{s}</span>' for s in resume_skills]), unsafe_allow_html=True)
        else:
            st.write("No matching skills found.")
        st.markdown('</div>', unsafe_allow_html=True)

    if job_description:
        job_skills = extract_skills(job_description)
        score, missing = calculate_ats_score(resume_skills, job_skills)

        st.markdown('<div class="score-circle">', unsafe_allow_html=True)
        st.markdown('<div class="score-label">📊 ATS MATCH SCORE</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="score-num">{score}%</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.progress(int(score))

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### ❌ Missing Skills")
        if missing:
            st.markdown("".join([f'<span class="missing-pill">{s}</span>' for s in missing]), unsafe_allow_html=True)
        else:
            st.write("Great! No major gaps found.")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    run = st.button("✨ Run Full AI Analysis", use_container_width=True)

    if run:
        with st.spinner("Analyzing with Gemini..."):
            result = analyze_resume(resume_text)

        st.markdown('<div class="score-circle">', unsafe_allow_html=True)
        st.markdown('<div class="score-label">🏆 OVERALL RESUME SCORE</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="score-num">{result.get("overall_score", 0)}/100</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.progress(int(result.get("overall_score", 0)))

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### 📝 Executive Summary")
        st.write(result.get("executive_summary", "N/A"))
        st.markdown('</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2, gap="medium")
        with c1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("### ✅ Top Strengths")
            for s in result.get("top_strengths", []):
                st.write(f"- {s}")
            st.markdown('</div>', unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("### 🔧 Main Improvements")
            for i in result.get("main_improvements", []):
                st.write(f"- {i}")
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### 📈 Performance Metrics")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Word Count", metrics["word_count"], metrics["length_rating"])
        m2.metric("Skills Detected", metrics["total_skills_detected"])
        m3.metric("Sections Found", len(metrics["sections_found"]))
        m4.metric("Has Metrics/Numbers", "Yes" if metrics["has_quantified_results"] else "No")
        st.caption(f"Sections detected: {', '.join(metrics['sections_found']) if metrics['sections_found'] else 'None'}")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### 🎯 Recommended Roles")
        for r in result.get("recommended_roles", []):
            st.write(f"**{r.get('role','')}** — {r.get('reason','')}")
        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("👆 Upload a PDF resume to get started.")

st.markdown("""
<div class="footer-note">
    Built with Streamlit, spaCy & Gemini API · For educational use only ·
    Not affiliated with any Applicant Tracking System provider
</div>
""", unsafe_allow_html=True)
