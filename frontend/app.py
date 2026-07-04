"""
Streamlit Frontend for Resume Screening Application
Beautiful UI for uploading resumes and viewing screening results
"""
import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="Resume Screening AI",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 3rem;
    }
    .skill-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        margin: 0.25rem;
        border-radius: 1rem;
        font-size: 0.875rem;
        font-weight: 500;
    }
    .matched {
        background-color: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
    }
    .unmatched {
        background-color: #f8d7da;
        color: #721c24;
        border: 1px solid #f5c6cb;
    }
    .percentage-circle {
        width: 120px;
        height: 120px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        font-weight: bold;
        margin: 0 auto;
    }
    .stProgress > div > div > div > div {
        background-color: #1f77b4;
    }
    .candidate-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        border-left: 5px solid #1f77b4;
    }
    .rank-1 { border-left-color: #ffd700 !important; background-color: #fffbf0 !important; }
    .rank-2 { border-left-color: #c0c0c0 !important; background-color: #fafafa !important; }
    .rank-3 { border-left-color: #cd7f32 !important; background-color: #fdf8f3 !important; }
</style>
""", unsafe_allow_html=True)

# API Configuration
# Use environment variable or default to localhost
API_BASE_URL = os.environ.get("API_URL", "http://localhost:8000")

def check_api_health():
    """Check if backend API is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def screen_resumes_api(files, skills, job_title):
    """Call backend API to screen resumes"""
    url = f"{API_BASE_URL}/screen"

    files_data = [("files", file) for file in files]
    data = {
        "skills": skills,
        "job_title": job_title
    }

    try:
        response = requests.post(url, files=files_data, data=data, timeout=60)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.json().get('detail', 'Unknown error')}")
            return None
    except Exception as e:
        st.error(f"Connection Error: {str(e)}")
        return None

def download_report(report_path):
    """Download report from backend"""
    try:
        url = f"{API_BASE_URL}/download/{report_path}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.text
        return None
    except:
        return None

def get_match_color(percentage):
    """Get color based on match percentage"""
    if percentage >= 80:
        return "#28a745"  # Green
    elif percentage >= 60:
        return "#ffc107"  # Yellow
    elif percentage >= 40:
        return "#fd7e14"  # Orange
    else:
        return "#dc3545"  # Red

def get_match_emoji(percentage):
    """Get emoji based on match percentage"""
    if percentage >= 80:
        return "🌟"
    elif percentage >= 60:
        return "✅"
    elif percentage >= 40:
        return "⚠️"
    else:
        return "❌"

# ==================== SIDEBAR ====================
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/resume.png", width=80)
    st.title("Resume Screener")
    st.markdown("---")

    # API Status
    if check_api_health():
        st.success("🟢 Backend Connected")
    else:
        st.error("🔴 Backend Offline")
        st.info("Make sure backend is running on port 8000")

    st.markdown("---")
    st.markdown("### How to Use")
    st.markdown("""
    1. **Upload 3 PDF resumes**
    2. **Enter 10 required skills** (comma-separated)
    3. **Add job title** (optional)
    4. **Click Screen Resumes**
    5. **View results & download report**
    """)

    st.markdown("---")
    st.markdown("### Supported Skills")
    with st.expander("View skill categories"):
        st.markdown("""
        **Programming:** Python, JavaScript, Java, C++, Go, Rust, etc.
        **Web:** React, Angular, Django, Flask, FastAPI, HTML, CSS
        **Databases:** SQL, MongoDB, Redis, PostgreSQL
        **Cloud:** AWS, Azure, GCP, Docker, Kubernetes
        **AI/ML:** Machine Learning, TensorFlow, PyTorch, NLP
        **Tools:** Git, Linux, REST API, GraphQL, Agile
        """)

# ==================== MAIN CONTENT ====================
st.markdown('<div class="main-header">📄 AI Resume Screening System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Upload resumes, define skills, and let AI find the best candidates</div>', unsafe_allow_html=True)

# Create tabs
upload_tab, results_tab = st.tabs(["🚀 Upload & Screen", "📊 Results Dashboard"])

# ==================== TAB 1: UPLOAD & SCREEN ====================
with upload_tab:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("📤 Upload Resumes")
        st.info("Upload exactly **3 PDF resumes** to compare candidates")

        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type="pdf",
            accept_multiple_files=True,
            help="Upload exactly 3 PDF resumes"
        )

        if uploaded_files:
            if len(uploaded_files) != 3:
                st.warning(f"⚠️ You uploaded {len(uploaded_files)} files. Please upload exactly 3 resumes.")
            else:
                st.success(f"✅ {len(uploaded_files)} resumes uploaded successfully!")
                for file in uploaded_files:
                    st.write(f"  • {file.name} ({file.size/1024:.1f} KB)")

    with col2:
        st.subheader("🎯 Job Requirements")

        job_title = st.text_input(
            "Job Title",
            placeholder="e.g., Senior Python Developer",
            help="Enter the job position title"
        )

        skills_input = st.text_area(
            "Required Skills (10 skills)",
            placeholder="Python, React, AWS, Docker, Machine Learning, SQL, Git, REST API, Linux, Agile",
            help="Enter exactly 10 skills separated by commas",
            height=100
        )

        # Parse and display skills count
        if skills_input:
            skills_list = [s.strip() for s in skills_input.split(",") if s.strip()]
            st.write(f"Skills entered: **{len(skills_list)}**")

            if len(skills_list) != 10:
                st.warning("⚠️ Please enter exactly 10 skills for best results")
            else:
                st.success("✅ 10 skills ready!")
                # Show skill pills
                skill_html = ""
                for skill in skills_list:
                    skill_html += f'<span class="skill-badge matched">{skill}</span>'
                st.markdown(skill_html, unsafe_allow_html=True)

    # Screen button
    st.markdown("---")
    screen_col1, screen_col2, screen_col3 = st.columns([1, 2, 1])

    with screen_col2:
        screen_disabled = not (uploaded_files and len(uploaded_files) == 3 and skills_input and len(skills_list) == 10)

        if st.button("🚀 SCREEN RESUMES NOW", type="primary", disabled=screen_disabled, use_container_width=True):
            with st.spinner("🔍 Analyzing resumes and matching skills..."):
                # Reset file pointers
                for file in uploaded_files:
                    file.seek(0)

                result = screen_resumes_api(uploaded_files, skills_input, job_title or "Job Position")

                if result and result.get("success"):
                    st.session_state.screening_result = result
                    st.session_state.skills_list = skills_list
                    st.session_state.job_title = job_title or "Job Position"
                    st.success("✅ Screening complete! View results in the 'Results Dashboard' tab.")
                    st.balloons()
                else:
                    st.error("❌ Screening failed. Please check backend connection.")

# ==================== TAB 2: RESULTS DASHBOARD ====================
with results_tab:
    if "screening_result" not in st.session_state:
        st.info("👈 Go to 'Upload & Screen' tab to start screening resumes")

        # Demo placeholder
        st.markdown("---")
        st.subheader("📊 Sample Results Preview")

        sample_data = pd.DataFrame({
            "Rank": [1, 2, 3],
            "Candidate": ["John Doe", "Jane Smith", "Mike Johnson"],
            "Match %": [85, 70, 55],
            "Matched Skills": ["8/10", "7/10", "5/10"],
            "Unmatched": [2, 3, 5]
        })
        st.dataframe(sample_data, use_container_width=True, hide_index=True)
    else:
        result = st.session_state.screening_result
        skills_list = st.session_state.skills_list
        job_title = st.session_state.job_title

        st.subheader(f"📊 Screening Results: {job_title}")

        # Top metrics
        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
        with metric_col1:
            st.metric("Total Candidates", result["total_candidates"])
        with metric_col2:
            avg_match = sum(r["match_percentage"] for r in result["results"]) / len(result["results"])
            st.metric("Avg Match %", f"{avg_match:.1f}%")
        with metric_col3:
            best_match = max(r["match_percentage"] for r in result["results"])
            st.metric("Best Match", f"{best_match}%")
        with metric_col4:
            total_skills = result["results"][0]["total_skills"]
            st.metric("Skills Required", total_skills)

        st.markdown("---")

        # Results for each candidate
        for i, candidate in enumerate(result["results"]):
            rank = candidate["rank"]
            percentage = candidate["match_percentage"]
            color = get_match_color(percentage)
            emoji = get_match_emoji(percentage)

            # Rank styling
            rank_class = f"rank-{rank}" if rank <= 3 else ""

            with st.container():
                st.markdown(f'<div class="candidate-card {rank_class}">', unsafe_allow_html=True)

                col1, col2, col3 = st.columns([1, 2, 1])

                with col1:
                    st.markdown(f"### {emoji} Rank #{rank}")
                    st.markdown(f"## {candidate['candidate_name']}")

                    # Circular progress indicator
                    fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=percentage,
                        domain={'x': [0, 1], 'y': [0, 1]},
                        gauge={
                            'axis': {'range': [0, 100]},
                            'bar': {'color': color},
                            'bgcolor': "white",
                            'borderwidth': 2,
                            'bordercolor': "gray",
                            'steps': [
                                {'range': [0, 40], 'color': '#ffebee'},
                                {'range': [40, 60], 'color': '#fff3e0'},
                                {'range': [60, 80], 'color': '#fffde7'},
                                {'range': [80, 100], 'color': '#e8f5e9'}
                            ],
                            'threshold': {
                                'line': {'color': "red", 'width': 4},
                                'thickness': 0.75,
                                'value': 80
                            }
                        }
                    ))
                    fig.update_layout(height=200, margin=dict(l=20, r=20, t=30, b=20))
                    st.plotly_chart(fig, use_container_width=True, key=f"gauge_{i}")

                with col2:
                    st.markdown("#### ✅ Matched Skills")
                    if candidate["matched_skills"]:
                        matched_html = ""
                        for skill in candidate["matched_skills"]:
                            freq = candidate["skill_frequency"].get(skill, 0)
                            badge = f'<span class="skill-badge matched">{skill}'
                            if freq > 1:
                                badge += f' ({freq}x)'
                            badge += '</span>'
                            matched_html += badge
                        st.markdown(matched_html, unsafe_allow_html=True)
                    else:
                        st.warning("No skills matched")

                    st.markdown("#### ❌ Unmatched Skills")
                    if candidate["unmatched_skills"]:
                        unmatched_html = ""
                        for skill in candidate["unmatched_skills"]:
                            unmatched_html += f'<span class="skill-badge unmatched">{skill}</span>'
                        st.markdown(unmatched_html, unsafe_allow_html=True)
                    else:
                        st.success("All skills matched! 🎉")

                with col3:
                    st.markdown("#### 📈 Stats")
                    st.write(f"**Matched:** {len(candidate['matched_skills'])}/{candidate['total_skills']}")
                    st.write(f"**Unmatched:** {len(candidate['unmatched_skills'])}")
                    st.write(f"**Match Rate:** {percentage}%")

                    # Progress bar
                    st.progress(percentage / 100)

                    # Recommendation
                    if percentage >= 80:
                        st.success("🌟 **Strong Match**")
                    elif percentage >= 60:
                        st.info("✅ **Good Match**")
                    elif percentage >= 40:
                        st.warning("⚠️ **Partial Match**")
                    else:
                        st.error("❌ **Weak Match**")

                st.markdown('</div>', unsafe_allow_html=True)
                st.markdown("---")

        # Comparison Chart
        st.subheader("📊 Candidate Comparison")

        chart_data = pd.DataFrame([
            {
                "Candidate": r["candidate_name"],
                "Match %": r["match_percentage"],
                "Matched": len(r["matched_skills"]),
                "Unmatched": len(r["unmatched_skills"])
            }
            for r in result["results"]
        ])

        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            fig_bar = px.bar(
                chart_data,
                x="Candidate",
                y="Match %",
                color="Match %",
                color_continuous_scale=["#dc3545", "#fd7e14", "#ffc107", "#28a745"],
                text="Match %",
                title="Match Percentage by Candidate"
            )
            fig_bar.update_traces(texttemplate='%{text}%', textposition='outside')
            st.plotly_chart(fig_bar, use_container_width=True, key="bar_chart")

        with col_chart2:
            fig_pie = px.pie(
                chart_data,
                names="Candidate",
                values="Match %",
                title="Match Distribution",
                color="Candidate"
            )
            st.plotly_chart(fig_pie, use_container_width=True, key="pie_chart")

        # Skills Breakdown
        st.subheader("🔍 Detailed Skills Breakdown")

        # Create comparison matrix
        all_skills = skills_list
        matrix_data = []

        for skill in all_skills:
            row = {"Skill": skill}
            for candidate in result["results"]:
                has_skill = skill in candidate["matched_skills"]
                freq = candidate["skill_frequency"].get(skill, 0) if has_skill else 0
                row[candidate["candidate_name"]] = freq if has_skill else 0
            matrix_data.append(row)

        matrix_df = pd.DataFrame(matrix_data)
        st.dataframe(
            matrix_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                col: st.column_config.NumberColumn(
                    col,
                    help="Mentions in resume (0 = not found)",
                    format="%d"
                )
                for col in matrix_df.columns if col != "Skill"
            }
        )

        # Download Report
        st.markdown("---")
        st.subheader("📥 Download Report")

        if result.get("report_path"):
            report_text = download_report(result["report_path"])
            if report_text:
                col_dl1, col_dl2 = st.columns(2)
                with col_dl1:
                    st.download_button(
                        label="📄 Download Text Report",
                        data=report_text,
                        file_name=f"screening_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain",
                        use_container_width=True
                    )
                with col_dl2:
                    # Create CSV summary
                    csv_data = pd.DataFrame([
                        {
                            "Rank": r["rank"],
                            "Candidate": r["candidate_name"],
                            "Match_Percentage": r["match_percentage"],
                            "Matched_Skills": ", ".join(r["matched_skills"]),
                            "Unmatched_Skills": ", ".join(r["unmatched_skills"]),
                            "Total_Skills": r["total_skills"]
                        }
                        for r in result["results"]
                    ])
                    st.download_button(
                        label="📊 Download CSV Summary",
                        data=csv_data.to_csv(index=False),
                        file_name=f"screening_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            else:
                st.warning("Report download unavailable. Backend may not support file serving.")

        # Reset button
        st.markdown("---")
        if st.button("🔄 Start New Screening", type="secondary", use_container_width=True):
            del st.session_state.screening_result
            del st.session_state.skills_list
            del st.session_state.job_title
            st.rerun()

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "Made with ❤️ using Streamlit + FastAPI | "
    "Resume Screening AI v1.0"
    "</div>",
    unsafe_allow_html=True
)
