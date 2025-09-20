import streamlit as st
import os

# Set page configuration
st.set_page_config(
    page_title="Resume Relevance Checker",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Create necessary directories if they don't exist
if not os.path.exists("uploads/resumes"):
    os.makedirs("uploads/resumes")
if not os.path.exists("uploads/job_descriptions"):
    os.makedirs("uploads/job_descriptions")

# Main app header
st.title("Automated Resume Relevance Check System")
st.subheader("Innomatics Research Labs")

# Dashboard overview
st.markdown("""
## Welcome to the Resume Relevance Checker

This system helps you:
- Automatically evaluate resumes against job requirements
- Generate relevance scores for each resume
- Identify skill gaps and missing qualifications
- Provide actionable feedback to candidates

### How it works:
1. Upload job descriptions in the **Job Description Upload** page
2. Upload candidate resumes in the **Resume Upload** page
3. View matching results and analytics in the **Results Dashboard**
""")

# Display key metrics in columns
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="Job Descriptions", value="0")
    
with col2:
    st.metric(label="Resumes Processed", value="0")
    
with col3:
    st.metric(label="Avg. Relevance Score", value="0%")

# Recent activity section
st.subheader("Recent Activity")
st.info("No recent activity. Start by uploading job descriptions and resumes.")

# Navigation sidebar
with st.sidebar:
    st.title("Navigation")
    st.page_link("app.py", label="Dashboard", icon="🏠")
    st.page_link("pages/upload_jd.py", label="Upload Job Descriptions", icon="📝")
    st.page_link("pages/upload_resume.py", label="Upload Resumes", icon="📄")
    st.page_link("pages/results.py", label="View Results", icon="📊")
    
    st.divider()
    st.markdown("### About")
    st.info("""
    **Automated Resume Relevance Check System**
    
    Developed for Innomatics Research Labs to streamline 
    the resume evaluation process across Hyderabad, 
    Bangalore, Pune, and Delhi NCR.
    """)