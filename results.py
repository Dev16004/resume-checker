import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Results Dashboard",
    page_icon="📊",
    layout="wide"
)

# Page header
st.title("Results Dashboard")
st.subheader("Resume Relevance Analysis and Insights")

# Check if resume metadata exists
if not os.path.exists("uploads/resumes/metadata.csv"):
    st.warning("No resume data available. Please upload resumes first.")
    st.stop()

# Load resume data
resume_data = pd.read_csv("uploads/resumes/metadata.csv")

# Check if job description metadata exists
if not os.path.exists("uploads/job_descriptions/metadata.csv"):
    st.warning("No job description data available. Please upload job descriptions first.")
    st.stop()

# Load job description data
jd_data = pd.read_csv("uploads/job_descriptions/metadata.csv")

# Dashboard metrics
st.markdown("## Dashboard Overview")

# Create metrics row
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Total Resumes",
        value=len(resume_data)
    )

with col2:
    st.metric(
        label="Active Job Descriptions",
        value=len(jd_data[jd_data["status"] == "Active"])
    )

with col3:
    avg_score = round(resume_data["relevance_score"].mean(), 1) if not resume_data.empty else 0
    st.metric(
        label="Average Relevance Score",
        value=f"{avg_score}/100"
    )

with col4:
    high_matches = len(resume_data[resume_data["verdict"] == "High"]) if not resume_data.empty else 0
    st.metric(
        label="High Suitability Matches",
        value=high_matches
    )

# Create tabs for different views
tab1, tab2, tab3 = st.tabs(["Resume Analysis", "Job Role Insights", "Candidate Feedback"])

# Tab 1: Resume Analysis
with tab1:
    st.markdown("### Resume Relevance Analysis")
    
    # Filters
    col_filter1, col_filter2 = st.columns(2)
    
    with col_filter1:
        job_filter = st.multiselect(
            "Filter by Job Role",
            options=resume_data["job_role"].unique().tolist() if not resume_data.empty else [],
            default=[]
        )
    
    with col_filter2:
        verdict_filter = st.multiselect(
            "Filter by Verdict",
            options=["High", "Medium", "Low"],
            default=[]
        )
    
    # Apply filters
    filtered_data = resume_data.copy()
    if job_filter:
        filtered_data = filtered_data[filtered_data["job_role"].isin(job_filter)]
    if verdict_filter:
        filtered_data = filtered_data[filtered_data["verdict"].isin(verdict_filter)]
    
    # Display filtered data
    if not filtered_data.empty:
        # Function to color code the relevance score
        def color_score(val):
            if val >= 75:
                return f'background-color: green; color: white'
            elif val >= 50:
                return f'background-color: orange; color: white'
            else:
                return f'background-color: red; color: white'
        
        # Apply styling to the dataframe
        styled_df = filtered_data[["candidate_name", "job_role", "upload_date", "relevance_score", "verdict", "status"]]
        st.dataframe(
            styled_df.style.applymap(
                lambda x: color_score(x) if isinstance(x, (int, float)) and x <= 100 else '',
                subset=['relevance_score']
            ),
            use_container_width=True,
            hide_index=True
        )
        
        # Visualization: Score Distribution
        st.markdown("### Score Distribution")
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Create histogram
        bins = [0, 50, 75, 100]
        labels = ['Low', 'Medium', 'High']
        colors = ['#ff6b6b', '#feca57', '#1dd1a1']
        
        # Count resumes in each bin
        hist_data = np.histogram(filtered_data['relevance_score'], bins=bins)[0]
        
        # Create bar chart
        ax.bar(labels, hist_data, color=colors, width=0.6)
        
        # Add labels and title
        ax.set_xlabel('Suitability Category')
        ax.set_ylabel('Number of Resumes')
        ax.set_title('Resume Distribution by Suitability')
        
        # Add count labels on top of bars
        for i, count in enumerate(hist_data):
            ax.text(i, count + 0.5, str(count), ha='center')
        
        st.pyplot(fig)
    else:
        st.info("No data available with the selected filters.")

# Tab 2: Job Role Insights
with tab2:
    st.markdown("### Job Role Performance")
    
    if not resume_data.empty:
        # Group by job role and calculate metrics
        job_metrics = resume_data.groupby('job_role').agg({
            'relevance_score': ['mean', 'min', 'max', 'count'],
            'verdict': lambda x: (x == 'High').sum() / len(x) * 100  # Percentage of high matches
        }).reset_index()
        
        # Flatten the column names
        job_metrics.columns = ['job_role', 'avg_score', 'min_score', 'max_score', 'resume_count', 'high_match_percent']
        
        # Round the scores
        job_metrics['avg_score'] = job_metrics['avg_score'].round(1)
        job_metrics['high_match_percent'] = job_metrics['high_match_percent'].round(1)
        
        # Display the metrics
        st.dataframe(job_metrics, use_container_width=True, hide_index=True)
        
        # Visualization: Average Score by Job Role
        st.markdown("### Average Score by Job Role")
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Sort by average score
        job_metrics_sorted = job_metrics.sort_values('avg_score', ascending=False)
        
        # Create bar chart
        bars = ax.bar(job_metrics_sorted['job_role'], job_metrics_sorted['avg_score'], color='#3498db')
        
        # Add labels and title
        ax.set_xlabel('Job Role')
        ax.set_ylabel('Average Relevance Score')
        ax.set_title('Average Relevance Score by Job Role')
        
        # Rotate x-axis labels for better readability
        plt.xticks(rotation=45, ha='right')
        
        # Add score labels on top of bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{height}',
                    ha='center', va='bottom')
        
        plt.tight_layout()
        st.pyplot(fig)
    else:
        st.info("No resume data available for job role insights.")

# Tab 3: Candidate Feedback
with tab3:
    st.markdown("### Candidate Feedback and Improvement Suggestions")
    
    # Select a candidate to view feedback
    if not resume_data.empty:
        selected_candidate = st.selectbox(
            "Select a candidate",
            options=resume_data["filename"].tolist(),
            format_func=lambda x: f"{resume_data[resume_data['filename'] == x]['candidate_name'].values[0]} - {resume_data[resume_data['filename'] == x]['job_role'].values[0]}"
        )
        
        if selected_candidate:
            # Get candidate details
            candidate_info = resume_data[resume_data["filename"] == selected_candidate].iloc[0]
            
            # Display candidate information
            col_info1, col_info2 = st.columns(2)
            
            with col_info1:
                st.markdown(f"**Candidate:** {candidate_info['candidate_name']}")
                st.markdown(f"**Email:** {candidate_info['email']}")
                st.markdown(f"**Job Role:** {candidate_info['job_role']}")
            
            with col_info2:
                st.markdown(f"**Relevance Score:** {candidate_info['relevance_score']}/100")
                
                # Display verdict with appropriate color
                if candidate_info['verdict'] == "High":
                    st.markdown(f"**Verdict:** <span style='color:green'>{candidate_info['verdict']} Suitability</span>", unsafe_allow_html=True)
                elif candidate_info['verdict'] == "Medium":
                    st.markdown(f"**Verdict:** <span style='color:orange'>{candidate_info['verdict']} Suitability</span>", unsafe_allow_html=True)
                else:
                    st.markdown(f"**Verdict:** <span style='color:red'>{candidate_info['verdict']} Suitability</span>", unsafe_allow_html=True)
            
            # Display feedback based on verdict (mock data for demo)
            st.markdown("### Feedback Summary")
            
            if candidate_info['verdict'] == "High":
                st.success("This candidate is a strong match for the role!")
                st.markdown("""
                **Strengths:**
                - Strong technical skills matching job requirements
                - Relevant experience in similar roles
                - Good educational background
                
                **Suggestions for Improvement:**
                - Consider adding more specific project details
                - Highlight leadership experience if available
                - Add any relevant certifications
                """)
            elif candidate_info['verdict'] == "Medium":
                st.warning("This candidate has potential but some gaps exist.")
                st.markdown("""
                **Strengths:**
                - Basic technical skills present
                - Some relevant experience
                
                **Areas for Improvement:**
                - Enhance technical skills in: Advanced Data Visualization, Cloud Computing
                - Add more specific project examples demonstrating required skills
                - Consider obtaining relevant certifications
                - Highlight any team collaboration experiences
                """)
            else:
                st.error("This candidate needs significant improvement to match the role.")
                st.markdown("""
                **Areas for Improvement:**
                - Develop core technical skills required for the role
                - Gain practical experience through projects or internships
                - Complete relevant courses or certifications
                - Restructure resume to highlight relevant experiences
                - Add specific examples of work related to the job requirements
                """)
            
            # Action buttons
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                if st.button("Send Feedback to Candidate"):
                    st.info("Feedback would be sent to the candidate's email (demo only).")
            
            with col_btn2:
                if st.button("Download Detailed Report"):
                    st.info("Detailed report would be downloaded (demo only).")
    else:
        st.info("No candidate data available for feedback.")