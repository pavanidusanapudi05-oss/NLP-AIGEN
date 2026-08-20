"""
AI Resume Analyzer & Job Match System
Streamlit Web Application
"""

import io
import os
import sys
import json
from pathlib import Path

# Ensure project root is in sys.path for Streamlit Community Cloud and local execution
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

from src.pdf_parser import parse_resume, extract_text_from_pdf
from src.similarity import calculate_match_analysis, categorize_match_level
from src.recommendations import (
    generate_improvement_suggestions,
    recommend_job_roles,
    analyze_keyword_frequencies,
    analyze_action_verbs,
    analyze_quantifiable_metrics
)
from src.text_preprocessing import ensure_nltk_resources

# Page Configuration
st.set_page_config(
    page_title="AI Resume Analyzer & Job Match System",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Resilient background setup
ensure_nltk_resources()

# Load sample data paths safely with relative paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_DATA_DIR = os.path.join(BASE_DIR, "sample_data")
SAMPLE_JDS_PATH = os.path.join(SAMPLE_DATA_DIR, "sample_job_descriptions.json")


def load_sample_job_descriptions() -> dict:
    """Load sample job descriptions if available."""
    if os.path.exists(SAMPLE_JDS_PATH):
        try:
            with open(SAMPLE_JDS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


SAMPLE_JDS = load_sample_job_descriptions()

# Custom CSS styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 1.2rem;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 600;
    }
    .skill-badge {
        display: inline-block;
        background-color: #EEF2FF;
        color: #4F46E5;
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 0.82rem;
        font-weight: 600;
        margin: 3px;
        border: 1px solid #C7D2FE;
    }
    .missing-badge {
        display: inline-block;
        background-color: #FEF2F2;
        color: #DC2626;
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 0.82rem;
        font-weight: 600;
        margin: 3px;
        border: 1px solid #FECACA;
    }
    .extra-badge {
        display: inline-block;
        background-color: #F0FDF4;
        color: #16A34A;
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 0.82rem;
        font-weight: 600;
        margin: 3px;
        border: 1px solid #BBF7D0;
    }
    .suggestion-box {
        background: #FFFFFF;
        border-left: 4px solid #3B82F6;
        border-radius: 6px;
        padding: 1rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)


# Initialize Session States
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "resume_meta" not in st.session_state:
    st.session_state.resume_meta = {}
if "resume_sections" not in st.session_state:
    st.session_state.resume_sections = {}
if "jd_text" not in st.session_state:
    st.session_state.jd_text = ""
if "sample_selected" not in st.session_state:
    st.session_state.sample_selected = None
if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = None


# Sidebar Setup
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=64)
    st.title("AI Resume Matcher")
    st.markdown("Automated Resume & Job Description Compatibility Engine using **NLP & ML**.")

    st.markdown("---")
    st.subheader("⚡ Quick Demo Presets")
    st.caption("Load pre-configured sample resumes & job descriptions:")

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("📊 Data Scientist", use_container_width=True):
            sample_ds_pdf = os.path.join(SAMPLE_DATA_DIR, "sample_resume_data_scientist.pdf")
            if os.path.exists(sample_ds_pdf):
                parsed = parse_resume(sample_ds_pdf)
                st.session_state.resume_text = parsed["raw_text"]
                st.session_state.resume_meta = parsed["metadata"]
                st.session_state.resume_sections = parsed["sections"]
                st.session_state.jd_text = SAMPLE_JDS.get("Senior Data Scientist / ML Engineer", "")
                st.session_state.sample_selected = "Senior Data Scientist"
                st.session_state.analysis_results = None
                st.success("Loaded Data Scientist Demo!")

    with col_btn2:
        if st.button("💻 Full Stack Dev", use_container_width=True):
            sample_fs_pdf = os.path.join(SAMPLE_DATA_DIR, "sample_resume_fullstack.pdf")
            if os.path.exists(sample_fs_pdf):
                parsed = parse_resume(sample_fs_pdf)
                st.session_state.resume_text = parsed["raw_text"]
                st.session_state.resume_meta = parsed["metadata"]
                st.session_state.resume_sections = parsed["sections"]
                st.session_state.jd_text = SAMPLE_JDS.get("Senior Full Stack React & Node Developer", "")
                st.session_state.sample_selected = "Senior Full Stack Dev"
                st.session_state.analysis_results = None
                st.success("Loaded Full Stack Demo!")

    if st.button("🧹 Clear / Reset All", use_container_width=True):
        st.session_state.resume_text = ""
        st.session_state.resume_meta = {}
        st.session_state.resume_sections = {}
        st.session_state.jd_text = ""
        st.session_state.sample_selected = None
        st.session_state.analysis_results = None
        st.rerun()

    st.markdown("---")
    with st.expander("⚙️ Scoring Model Weights"):
        st.caption("Customize the weights for the composite ATS match score:")
        w_skill = st.slider("Skill Overlap Weight", 0.0, 1.0, 0.50, 0.05)
        w_tfidf = st.slider("TF-IDF Cosine Similarity", 0.0, 1.0, 0.35, 0.05)
        w_kw = st.slider("Keyword Coverage Weight", 0.0, 1.0, 0.15, 0.05)

        total_weight = w_skill + w_tfidf + w_kw
        if total_weight > 0:
            norm_skill = round(w_skill / total_weight, 3)
            norm_tfidf = round(w_tfidf / total_weight, 3)
            norm_kw = round(w_kw / total_weight, 3)
        else:
            norm_skill, norm_tfidf, norm_kw = 0.5, 0.35, 0.15

        st.caption(f"Normalized Weights: Skills ({int(norm_skill*100)}%), TF-IDF ({int(norm_tfidf*100)}%), Keywords ({int(norm_kw*100)}%)")

    st.markdown("---")
    st.markdown("""
    **Technologies Used:**
    - Python, Streamlit
    - NLTK & Scikit-learn
    - TF-IDF Vectorization
    - Cosine Similarity
    - PyPDF In-Memory Engine
    - Plotly Interactive Charts
    """)


# Main Header
st.markdown('<div class="main-header">📄 AI Resume Analyzer & Job Match System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Evaluate candidate resumes against job descriptions with NLP skill extraction, TF-IDF vector similarity, and ATS optimization recommendations.</div>', unsafe_allow_html=True)


# Input Section (2 Columns)
col_resume, col_jd = st.columns(2)

with col_resume:
    st.subheader("1. Candidate Resume (PDF)")

    uploaded_pdf = st.file_uploader(
        "Upload Resume in PDF format",
        type=["pdf"],
        help="Upload a standard PDF resume with selectable text."
    )

    if uploaded_pdf is not None:
        with st.spinner("Extracting text from PDF..."):
            parsed = parse_resume(uploaded_pdf)
            if not parsed["success"]:
                st.error(f"❌ Error reading PDF: {parsed['error']}")
                st.session_state.resume_text = ""
                st.session_state.resume_meta = {}
                st.session_state.resume_sections = {}
            else:
                st.session_state.resume_text = parsed["raw_text"]
                st.session_state.resume_meta = parsed["metadata"]
                st.session_state.resume_sections = parsed["sections"]
                st.session_state.sample_selected = None
                st.success(f"✅ Extracted {parsed['metadata']['word_count']} words ({parsed['metadata']['page_count']} page(s))")

    if st.session_state.resume_text:
        meta = st.session_state.resume_meta
        st.info(f"📄 **Current Resume:** {meta.get('filename', 'Custom Upload')} | **Words:** {meta.get('word_count', len(st.session_state.resume_text.split()))} | **Pages:** {meta.get('page_count', 1)}")

with col_jd:
    st.subheader("2. Target Job Description")

    jd_input_mode = st.radio("Input Method:", ["✏️ Paste Text", "📂 Upload File (TXT/PDF)"], horizontal=True, label_visibility="collapsed")

    if jd_input_mode == "✏️ Paste Text":
        jd_input_text = st.text_area(
            "Paste the complete Job Description text here:",
            value=st.session_state.jd_text,
            height=210,
            placeholder="Paste responsibilities, requirements, technical qualifications, and skills..."
        )
        st.session_state.jd_text = jd_input_text
    else:
        uploaded_jd_file = st.file_uploader("Upload Job Description (PDF or TXT)", type=["pdf", "txt"])
        if uploaded_jd_file is not None:
            if uploaded_jd_file.name.endswith(".pdf"):
                text, _, err = extract_text_from_pdf(uploaded_jd_file)
                if err:
                    st.error(f"❌ Could not read PDF JD: {err}")
                else:
                    st.session_state.jd_text = text
                    st.success("✅ Job Description PDF extracted successfully!")
            else:
                try:
                    text = uploaded_jd_file.read().decode("utf-8")
                    st.session_state.jd_text = text
                    st.success("✅ Job Description TXT loaded successfully!")
                except Exception as e:
                    st.error(f"❌ Error decoding file: {e}")

        if st.session_state.jd_text:
            st.text_area("Loaded Job Description:", value=st.session_state.jd_text, height=130, disabled=True)

    if st.session_state.jd_text:
        st.caption(f"💼 **JD Word Count:** {len(st.session_state.jd_text.split())} words")


# Analyze CTA Button
st.markdown("<br>", unsafe_allow_html=True)
btn_col1, btn_col2, btn_col3 = st.columns([1, 2, 1])

with btn_col2:
    analyze_clicked = st.button("🚀 Analyze & Match Resume", type="primary", use_container_width=True)

if analyze_clicked:
    if not st.session_state.resume_text.strip():
        st.error("⚠️ Please upload a valid PDF resume or choose a quick demo preset first.")
    elif not st.session_state.jd_text.strip():
        st.error("⚠️ Please enter or upload a Job Description to compare against.")
    else:
        with st.spinner("Running NLP Skill Extraction, TF-IDF Vectorization, and Composite Scoring..."):
            results = calculate_match_analysis(
                resume_text=st.session_state.resume_text,
                jd_text=st.session_state.jd_text,
                skill_weight=norm_skill,
                tfidf_weight=norm_tfidf,
                keyword_weight=norm_kw
            )
            st.session_state.analysis_results = results


# Render Dashboard if analysis results exist
if st.session_state.analysis_results and "error" not in st.session_state.analysis_results:
    res = st.session_state.analysis_results
    resume_text = st.session_state.resume_text
    jd_text = st.session_state.jd_text

    st.markdown("---")
    st.markdown("## 📊 Analysis Dashboard & Match Results")

    # Top Hero Metrics Row
    col_score_gauge, col_m1, col_m2, col_m3 = st.columns([1.5, 1, 1, 1])

    with col_score_gauge:
        score = res["overall_score"]
        tier_name = res["match_tier"]
        tier_color = res["tier_color"]

        # Plotly Gauge Chart for Match Score
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            number={'suffix': "%", 'font': {'size': 38, 'color': tier_color}},
            title={'text': f"<b>{tier_name}</b>", 'font': {'size': 18, 'color': '#1E293B'}},
            gauge={
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#CBD5E1"},
                'bar': {'color': tier_color},
                'bgcolor': "#F1F5F9",
                'borderwidth': 1,
                'bordercolor': "#E2E8F0",
                'steps': [
                    {'range': [0, 40], 'color': 'rgba(239, 68, 68, 0.15)'},
                    {'range': [40, 60], 'color': 'rgba(245, 158, 11, 0.15)'},
                    {'range': [60, 80], 'color': 'rgba(59, 130, 246, 0.15)'},
                    {'range': [80, 100], 'color': 'rgba(16, 185, 129, 0.15)'}
                ],
                'threshold': {
                    'line': {'color': tier_color, 'width': 3},
                    'thickness': 0.8,
                    'value': score
                }
            }
        ))
        fig_gauge.update_layout(height=230, margin=dict(l=15, r=15, t=30, b=10))
        st.plotly_chart(fig_gauge, use_container_width=True)

    with col_m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #4F46E5;">{res['skill_match_percentage']}%</div>
            <div class="metric-label">Skill Overlap Recall</div>
            <div style="font-size:0.8rem; color:#64748B; margin-top:4px;">
                {res['skill_metrics']['matched_count']} of {len(res['jd_skills_extracted']['skills'])} JD skills found
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_m2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #0284C7;">{res['tfidf_cosine_similarity']}%</div>
            <div class="metric-label">TF-IDF Similarity</div>
            <div style="font-size:0.8rem; color:#64748B; margin-top:4px;">
                N-gram contextual cosine match
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_m3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #059669;">{res['keyword_coverage_percentage']}%</div>
            <div class="metric-label">Keyword Density</div>
            <div style="font-size:0.8rem; color:#64748B; margin-top:4px;">
                {res['keyword_metrics']['covered_count']} of {res['keyword_metrics']['total_evaluated']} top keywords covered
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"> **Match Verdict:** {res['tier_description']}")

    # Detailed Interactive Tabs
    tab_skills, tab_visuals, tab_recs, tab_roles, tab_doc = st.tabs([
        "🎯 Skill Gap Analysis",
        "📊 Visual Comparisons & Keywords",
        "💡 Resume Improvement Suggestions",
        "🚀 Best-Fit Job Roles",
        "📄 Document & Section Inspector"
    ])

    # TAB 1: Skill Gap Analysis
    with tab_skills:
        st.subheader("Skills Overlap & Gap Breakdown")
        col_matched, col_missing, col_extra = st.columns(3)

        matched_list = res["skill_metrics"]["matched_skills"]
        missing_list = res["skill_metrics"]["missing_skills"]
        extra_list = res["skill_metrics"]["extra_skills"]

        with col_matched:
            st.markdown(f"#### ✅ Matched Skills ({len(matched_list)})")
            st.caption("Skills required by the job that are present in your resume:")
            if matched_list:
                badges = "".join([f'<span class="skill-badge">{s}</span>' for s in matched_list])
                st.markdown(badges, unsafe_allow_html=True)
            else:
                st.write("No direct canonical skill matches found.")

        with col_missing:
            st.markdown(f"#### ❌ Missing Skills ({len(missing_list)})")
            st.caption("Skills demanded by the job that are NOT found in your resume:")
            if missing_list:
                badges = "".join([f'<span class="missing-badge">{s}</span>' for s in missing_list])
                st.markdown(badges, unsafe_allow_html=True)
            else:
                st.success("🎉 Outstanding! No critical skill gaps identified.")

        with col_extra:
            st.markdown(f"#### 🌟 Additional Resume Skills ({len(extra_list)})")
            st.caption("Skills you possess that give extra value beyond the JD:")
            if extra_list:
                badges = "".join([f'<span class="extra-badge">{s}</span>' for s in extra_list[:25]])
                st.markdown(badges, unsafe_allow_html=True)
                if len(extra_list) > 25:
                    st.caption(f"+ {len(extra_list) - 25} more")
            else:
                st.write("No additional unique skills detected.")

        st.markdown("---")
        st.subheader("📂 Resume Skills by Category")
        cat_skills = res["resume_skills_extracted"]["categorized_skills"]
        if cat_skills:
            cat_cols = st.columns(min(3, len(cat_skills)))
            for i, (cat_name, skills_in_cat) in enumerate(cat_skills.items()):
                with cat_cols[i % len(cat_cols)]:
                    with st.expander(f"**{cat_name}** ({len(skills_in_cat)})", expanded=True):
                        st.markdown(" ".join([f"`{s}`" for s in skills_in_cat]))

    # TAB 2: Visual Comparisons & Keywords
    with tab_visuals:
        st.subheader("Visual Analytics & Keyword Frequency")

        col_v1, col_v2 = st.columns([1.2, 1])

        with col_v1:
            st.markdown("#### 🔍 Top Job Description Keywords vs. Resume Frequency")
            kw_data = analyze_keyword_frequencies(resume_text, jd_text, top_n=12)
            if kw_data:
                df_kw = pd.DataFrame(kw_data)
                fig_kw = go.Figure()
                fig_kw.add_trace(go.Bar(
                    y=df_kw["keyword"],
                    x=df_kw["jd_frequency"],
                    name="Job Description Count",
                    orientation="h",
                    marker_color="#6366F1"
                ))
                fig_kw.add_trace(go.Bar(
                    y=df_kw["keyword"],
                    x=df_kw["resume_frequency"],
                    name="Resume Count",
                    orientation="h",
                    marker_color="#10B981"
                ))
                fig_kw.update_layout(
                    barmode="group",
                    yaxis=dict(autorange="reversed"),
                    margin=dict(l=20, r=20, t=20, b=20),
                    height=380,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                st.plotly_chart(fig_kw, use_container_width=True)

        with col_v2:
            st.markdown("#### 📈 Multi-Dimensional Competency Radar")
            verbs = analyze_action_verbs(resume_text)
            metrics = analyze_quantifiable_metrics(resume_text)

            categories = [
                "Skill Overlap",
                "TF-IDF Similarity",
                "Keyword Coverage",
                "Action Verbs",
                "Quantifiable Impact"
            ]
            values = [
                res["skill_match_percentage"],
                res["tfidf_cosine_similarity"],
                res["keyword_coverage_percentage"],
                verbs["strength_score"],
                metrics["score"]
            ]

            fig_radar = go.Figure(data=go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill='toself',
                fillcolor='rgba(99, 102, 241, 0.25)',
                line=dict(color='#4F46E5', width=2)
            ))
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                showlegend=False,
                height=380,
                margin=dict(l=40, r=40, t=30, b=30)
            )
            st.plotly_chart(fig_radar, use_container_width=True)

    # TAB 3: Resume Improvement Suggestions
    with tab_recs:
        st.subheader("💡 Tailored ATS & Content Improvement Suggestions")
        detected_secs = st.session_state.resume_sections
        suggestions = generate_improvement_suggestions(resume_text, jd_text, res, detected_secs)

        if suggestions:
            for s in suggestions:
                priority_color = "#EF4444" if s["priority"] == "High" else "#F59E0B" if s["priority"] == "Medium" else "#10B981"
                st.markdown(f"""
                <div class="suggestion-box" style="border-left-color: {priority_color};">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 6px;">
                        <span style="font-weight:700; font-size:1.02rem; color:#1E293B;">{s['title']}</span>
                        <span style="background:{priority_color}1A; color:{priority_color}; font-size:0.75rem; font-weight:700; padding:2px 8px; border-radius:12px;">{s['priority']} Priority</span>
                    </div>
                    <div style="font-size:0.85rem; color:#64748B; margin-bottom:4px;"><b>Category:</b> {s['category']}</div>
                    <div style="font-size:0.92rem; color:#334155; line-height:1.4;">{s['description']}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("No critical suggestions! Your resume matches the job description exceptionally well.")

        st.markdown("---")
        col_audit1, col_audit2 = st.columns(2)
        with col_audit1:
            verbs = analyze_action_verbs(resume_text)
            st.markdown("#### ⚡ Action Verb Audit")
            st.write(f"Detected **{verbs['verb_count']}** strong action verbs.")
            if verbs["found_verbs"]:
                st.caption(", ".join([f"*{v}*" for v in verbs["found_verbs"][:15]]))

        with col_audit2:
            metrics = analyze_quantifiable_metrics(resume_text)
            st.markdown("#### 🔢 Measurable Impact Audit")
            st.write(f"Detected **{metrics['metric_count']}** quantifiable metrics / data points.")
            if metrics["is_sufficient"]:
                st.caption("✅ Good usage of concrete numbers and business metrics.")
            else:
                st.caption("⚠️ Consider adding more percentages, revenue impact, or scale metrics.")

    # TAB 4: Best-Fit Job Roles
    with tab_roles:
        st.subheader("🚀 Alternative Career Roles Based on Your Skills")
        st.caption("Here is how your current resume skill profile benchmarks against standard industry job profiles:")

        recommended_roles = recommend_job_roles(resume_text, top_k=5)
        if recommended_roles:
            for role_info in recommended_roles:
                col_r1, col_r2 = st.columns([1.2, 2.5])
                with col_r1:
                    fit = role_info["fit_score"]
                    color = "#10B981" if fit >= 70 else "#3B82F6" if fit >= 50 else "#F59E0B"
                    st.markdown(f"### {role_info['role']}")
                    st.markdown(f"<span style='font-size:1.6rem; font-weight:800; color:{color};'>{fit}% Fit</span>", unsafe_allow_html=True)
                    st.caption(role_info["description"])
                with col_r2:
                    st.markdown(f"**Matched Core Skills ({role_info['matched_core_count']}/{role_info['total_core_skills']}):**")
                    if role_info["matched_core_skills"]:
                        st.markdown(" ".join([f"`{s}`" for s in role_info["matched_core_skills"]]))
                    else:
                        st.write("None")

                    if role_info["recommended_skills_to_learn"]:
                        st.markdown("**Recommended Skills to Learn:**")
                        st.markdown(" ".join([f"<span class='missing-badge'>{s}</span>" for s in role_info["recommended_skills_to_learn"]]), unsafe_allow_html=True)
                st.markdown("---")

    # TAB 5: Document & Section Inspector
    with tab_doc:
        st.subheader("📄 Document Details & Extracted Sections")
        meta = res.get("metadata", st.session_state.resume_meta)
        if meta:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("File Name", meta.get("filename", "Uploaded PDF"))
            c2.metric("Page Count", meta.get("page_count", 1))
            c3.metric("Word Count", meta.get("word_count", len(resume_text.split())))
            c4.metric("Character Count", meta.get("char_count", len(resume_text)))

        sections = st.session_state.resume_sections
        if sections:
            st.markdown("#### Detected Resume Sections")
            for sec_name, sec_content in sections.items():
                with st.expander(f"📌 Section: **{sec_name}**"):
                    st.write(sec_content)

        with st.expander("🔍 View Raw Extracted Resume Text"):
            st.text_area("Resume Raw Text", value=resume_text, height=250, disabled=True)

    # Export Report Section
    st.markdown("---")
    st.subheader("📥 Export Evaluation Report")

    # Build report text
    report_text = f"""# AI Resume Match & ATS Evaluation Report

- Target Role / Job Match Score: {res['overall_score']}% ({res['match_tier']})
- Skill Overlap Recall: {res['skill_match_percentage']}%
- TF-IDF Content Similarity: {res['tfidf_cosine_similarity']}%
- Keyword Coverage: {res['keyword_coverage_percentage']}%

---

## 1. Matched Skills ({len(res['skill_metrics']['matched_skills'])})
{', '.join(res['skill_metrics']['matched_skills']) if res['skill_metrics']['matched_skills'] else 'None'}

## 2. Missing Skills Required by JD ({len(res['skill_metrics']['missing_skills'])})
{', '.join(res['skill_metrics']['missing_skills']) if res['skill_metrics']['missing_skills'] else 'None'}

## 3. Resume Improvement Recommendations
"""
    for idx, s in enumerate(suggestions, 1):
        report_text += f"\n{idx}. [{s['priority']} Priority] {s['title']}\n   {s['description']}\n"

    report_text += f"\n---\nReport generated by AI Resume Analyzer & Job Match System.\n"

    st.download_button(
        label="📥 Download Full Analysis Report (.md)",
        data=report_text,
        file_name="resume_job_match_report.md",
        mime="text/markdown"
    )

elif st.session_state.analysis_results and "error" in st.session_state.analysis_results:
    st.error(f"❌ Analysis Error: {st.session_state.analysis_results['error']}")
