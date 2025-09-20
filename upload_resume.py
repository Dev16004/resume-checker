import streamlit as st
import os
import pandas as pd
from datetime import datetime
import random  # For demo purposes to generate random scores

# Page configuration
st.set_page_config(
    page_title="Upload Resumes",
    page_icon="📄",
    layout="wide"
)

# Page header
st.title("Resume Upload")
st.subheader("Upload and analyze candidate resumes")

# Create necessary directory if it doesn't exist
if not os.path.exists("uploads/resumes"):
    os.makedirs("uploads/resumes")

# Function to save uploaded resume
def save_resume(uploaded_file, candidate_name, email, job_role):
    # Create a timestamp for unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{candidate_name}_{timestamp}.pdf"
    filepath = os.path.join("uploads/resumes", filename)
    
    # Save the file
    with open(filepath, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    # Save metadata
    if os.path.exists("uploads/resumes/metadata.csv"):
        metadata = pd.read_csv("uploads/resumes/metadata.csv")
    else:
        metadata = pd.DataFrame(columns=["filename", "candidate_name", "email", "job_role", "upload_date", "status", "relevance_score"])
    
    # For demo purposes, generate a random relevance score
    relevance_score = random.randint(30, 95)
    
    # Determine verdict based on score
    if relevance_score >= 75:
        verdict = "High"
    elif relevance_score >= 50:
        verdict = "Medium"
    else:
        verdict = "Low"
    
    new_row = {
        "filename": filename,
        "candidate_name": candidate_name,
        "email": email,
        "job_role": job_role,
        "upload_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Pending Review",
        "relevance_score": relevance_score,
        "verdict": verdict
    }
    
    metadata = pd.concat([metadata, pd.DataFrame([new_row])], ignore_index=True)
    metadata.to_csv("uploads/resumes/metadata.csv", index=False)
    
    return True, relevance_score, verdict

# Get available job roles from job descriptions metadata
def get_available_jobs():
    if os.path.exists("uploads/job_descriptions/metadata.csv"):
        jd_data = pd.read_csv("uploads/job_descriptions/metadata.csv")
        # Only return active job roles
        active_jobs = jd_data[jd_data["status"] == "Active"]
        if not active_jobs.empty:
            return [(row["company"] + " - " + row["role"]) for _, row in active_jobs.iterrows()]
    return ["No active job roles available"]

# Create two columns for the layout
col1, col2 = st.columns([2, 3])

# Upload form in the first column
with col1:
    st.markdown("### Upload Resume")
    
    with st.form("resume_upload_form"):
        candidate_name = st.text_input("Candidate Name", placeholder="e.g., John Doe")
        email = st.text_input("Email Address", placeholder="e.g., john.doe@example.com")
        
        # Job role selection from available jobs
        available_jobs = get_available_jobs()
        job_role = st.selectbox(
            "Job Role",
            options=available_jobs
        )
        
        uploaded_file = st.file_uploader("Upload Resume", type=["pdf", "docx"])
        
        submit_button = st.form_submit_button("Upload & Analyze Resume")
        
        if submit_button and uploaded_file is not None:
            if candidate_name and email and job_role != "No active job roles available":
                success, score, verdict = save_resume(uploaded_file, candidate_name, email, job_role)
                if success:
                    st.success(f"Resume for {candidate_name} uploaded successfully!")
                    
                    # Display the analysis result
                    st.markdown("### Quick Analysis Result")
                    st.markdown(f"**Relevance Score:** {score}/100")
                    
                    # Display verdict with appropriate color
                    if verdict == "High":
                        st.markdown(f"**Verdict:** <span style='color:green'>{verdict} Suitability</span>", unsafe_allow_html=True)
                    elif verdict == "Medium":
                        st.markdown(f"**Verdict:** <span style='color:orange'>{verdict} Suitability</span>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"**Verdict:** <span style='color:red'>{verdict} Suitability</span>", unsafe_allow_html=True)
                    
                    st.markdown("View detailed analysis in the Results page.")
            else:
                if job_role == "No active job roles available":
                    st.error("No active job roles available. Please add job descriptions first.")
                else:
                    st.error("Please fill in all required fields.")

# Display existing resumes in the second column
with col2:
    st.markdown("### Uploaded Resumes")
    
    # Check if metadata file exists
    if os.path.exists("uploads/resumes/metadata.csv"):
        resume_data = pd.read_csv("uploads/resumes/metadata.csv")
        
        # Add filters
        st.markdown("#### Filter Resumes")
        col_filter1, col_filter2 = st.columns(2)
        
        with col_filter1:
            job_filter = st.multiselect(
                "Job Role",
                options=resume_data["job_role"].unique().tolist(),
                default=[]
            )
        
        with col_filter2:
            verdict_filter = st.multiselect(
                "Verdict",
                options=["High", "Medium", "Low"],
                default=[]
            )
        
        # Apply filters
        filtered_data = resume_data
        if job_filter:
            filtered_data = filtered_data[filtered_data["job_role"].isin(job_filter)]
        if verdict_filter:
            filtered_data = filtered_data[filtered_data["verdict"].isin(verdict_filter)]
        
        # Display the filtered data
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
            styled_df = filtered_data[["candidate_name", "job_role", "upload_date", "relevance_score", "verdict"]]
            st.dataframe(
                styled_df.style.applymap(
                    lambda x: color_score(x) if isinstance(x, (int, float)) and x <= 100 else '',
                    subset=['relevance_score']
                ),
                use_container_width=True,
                hide_index=True
            )
            
            # Allow viewing resume details
            selected_resume = st.selectbox(
                "Select a resume to view details",
                options=filtered_data["filename"].tolist(),
                format_func=lambda x: f"{filtered_data[filtered_data['filename'] == x]['candidate_name'].values[0]} - {filtered_data[filtered_data['filename'] == x]['job_role'].values[0]}"
            )
            
            if selected_resume:
                resume_path = os.path.join("uploads/resumes", selected_resume)
                if os.path.exists(resume_path):
                    # Get resume details
                    resume_info = filtered_data[filtered_data["filename"] == selected_resume].iloc[0]
                    
                    with st.expander("Resume Details", expanded=True):
                        col_info1, col_info2 = st.columns(2)
                        
                        with col_info1:
                            st.markdown(f"**Candidate:** {resume_info['candidate_name']}")
                            st.markdown(f"**Email:** {resume_info['email']}")
                            st.markdown(f"**Job Role:** {resume_info['job_role']}")
                        
                        with col_info2:
                            st.markdown(f"**Upload Date:** {resume_info['upload_date']}")
                            st.markdown(f"**Relevance Score:** {resume_info['relevance_score']}/100")
                            
                            # Display verdict with appropriate color
                            if resume_info['verdict'] == "High":
                                st.markdown(f"**Verdict:** <span style='color:green'>{resume_info['verdict']} Suitability</span>", unsafe_allow_html=True)
                            elif resume_info['verdict'] == "Medium":
                                st.markdown(f"**Verdict:** <span style='color:orange'>{resume_info['verdict']} Suitability</span>", unsafe_allow_html=True)
                            else:
                                st.markdown(f"**Verdict:** <span style='color:red'>{resume_info['verdict']} Suitability</span>", unsafe_allow_html=True)
                        
                        # Mock missing skills (for demo purposes)
                        st.markdown("### Missing Skills")
                        if resume_info['verdict'] == "High":
                            st.info("No critical skills missing. Candidate has a strong match for this role.")
                        elif resume_info['verdict'] == "Medium":
                            st.warning("Some skills could be improved:")
                            st.markdown("- Advanced Data Visualization")
                            st.markdown("- Cloud Computing (AWS/Azure)")
                            st.markdown("- Experience with Big Data technologies")
                        else:
                            st.error("Critical skills missing:")
                            st.markdown("- Python Programming")
                            st.markdown("- SQL Database Knowledge")
                            st.markdown("- Machine Learning Fundamentals")
                            st.markdown("- Data Analysis Experience")
                        
                        # Actions
                        col_actions1, col_actions2 = st.columns(2)
                        with col_actions1:
                            if st.button("Mark as Reviewed", key="review_btn"):
                                # Update status in metadata
                                resume_data.loc[resume_data["filename"] == selected_resume, "status"] = "Reviewed"
                                resume_data.to_csv("uploads/resumes/metadata.csv", index=False)
                                st.success("Resume marked as reviewed!")
                                st.rerun()
                        
                        with col_actions2:
                            if st.button("Delete Resume", key="delete_resume_btn"):
                                # Remove file and update metadata
                                os.remove(resume_path)
                                resume_data = resume_data[resume_data["filename"] != selected_resume]
                                resume_data.to_csv("uploads/resumes/metadata.csv", index=False)
                                st.success("Resume deleted successfully!")
                                st.rerun()
        else:
            st.info("No resumes match the selected filters.")
    else:
        st.info("No resumes uploaded yet. Use the form to upload your first resume.")