import streamlit as st
import os
import pandas as pd
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Upload Job Descriptions",
    page_icon="📝",
    layout="wide"
)

# Page header
st.title("Job Description Upload")
st.subheader("Upload and manage job requirements")

# Create necessary directory if it doesn't exist
if not os.path.exists("uploads/job_descriptions"):
    os.makedirs("uploads/job_descriptions")

# Function to save uploaded job description
def save_jd(uploaded_file, company_name, role_title, location):
    # Create a timestamp for unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{company_name}_{role_title}_{timestamp}.txt"
    filepath = os.path.join("uploads/job_descriptions", filename)
    
    # Save the file
    with open(filepath, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    # Save metadata
    if os.path.exists("uploads/job_descriptions/metadata.csv"):
        metadata = pd.read_csv("uploads/job_descriptions/metadata.csv")
    else:
        metadata = pd.DataFrame(columns=["filename", "company", "role", "location", "upload_date", "status"])
    
    new_row = {
        "filename": filename,
        "company": company_name,
        "role": role_title,
        "location": location,
        "upload_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Active"
    }
    
    metadata = pd.concat([metadata, pd.DataFrame([new_row])], ignore_index=True)
    metadata.to_csv("uploads/job_descriptions/metadata.csv", index=False)
    
    return True

# Create two columns for the layout
col1, col2 = st.columns([2, 3])

# Upload form in the first column
with col1:
    st.markdown("### Upload New Job Description")
    
    with st.form("jd_upload_form"):
        company_name = st.text_input("Company Name", placeholder="e.g., Innomatics Research Labs")
        role_title = st.text_input("Job Title", placeholder="e.g., Data Scientist")
        
        # Location selection with common locations for Innomatics
        location = st.selectbox(
            "Location",
            ["Hyderabad", "Bangalore", "Pune", "Delhi NCR", "Remote", "Other"]
        )
        
        uploaded_file = st.file_uploader("Upload Job Description", type=["txt", "pdf", "docx"])
        
        # Key skills extraction
        st.markdown("### Key Skills Required")
        st.text_area("Enter key skills (one per line)", placeholder="Python\nSQL\nMachine Learning\nData Analysis")
        
        submit_button = st.form_submit_button("Upload Job Description")
        
        if submit_button and uploaded_file is not None:
            if company_name and role_title:
                success = save_jd(uploaded_file, company_name, role_title, location)
                if success:
                    st.success(f"Job description for {role_title} at {company_name} uploaded successfully!")
            else:
                st.error("Please fill in all required fields.")

# Display existing job descriptions in the second column
with col2:
    st.markdown("### Existing Job Descriptions")
    
    # Check if metadata file exists
    if os.path.exists("uploads/job_descriptions/metadata.csv"):
        jd_data = pd.read_csv("uploads/job_descriptions/metadata.csv")
        
        # Add filters
        st.markdown("#### Filter Job Descriptions")
        col_filter1, col_filter2 = st.columns(2)
        
        with col_filter1:
            company_filter = st.multiselect(
                "Company",
                options=jd_data["company"].unique().tolist(),
                default=[]
            )
        
        with col_filter2:
            location_filter = st.multiselect(
                "Location",
                options=jd_data["location"].unique().tolist(),
                default=[]
            )
        
        # Apply filters
        filtered_data = jd_data
        if company_filter:
            filtered_data = filtered_data[filtered_data["company"].isin(company_filter)]
        if location_filter:
            filtered_data = filtered_data[filtered_data["location"].isin(location_filter)]
        
        # Display the filtered data
        if not filtered_data.empty:
            st.dataframe(
                filtered_data[["company", "role", "location", "upload_date", "status"]],
                use_container_width=True,
                hide_index=True
            )
            
            # Allow viewing job description content
            selected_jd = st.selectbox(
                "Select a job description to view details",
                options=filtered_data["filename"].tolist(),
                format_func=lambda x: f"{filtered_data[filtered_data['filename'] == x]['company'].values[0]} - {filtered_data[filtered_data['filename'] == x]['role'].values[0]}"
            )
            
            if selected_jd:
                jd_path = os.path.join("uploads/job_descriptions", selected_jd)
                if os.path.exists(jd_path):
                    with open(jd_path, "r") as f:
                        jd_content = f.read()
                    
                    with st.expander("Job Description Content", expanded=True):
                        st.text_area("", value=jd_content, height=300, disabled=True)
                        
                        col_actions1, col_actions2 = st.columns(2)
                        with col_actions1:
                            if st.button("Mark as Inactive", key="inactive_btn"):
                                # Update status in metadata
                                jd_data.loc[jd_data["filename"] == selected_jd, "status"] = "Inactive"
                                jd_data.to_csv("uploads/job_descriptions/metadata.csv", index=False)
                                st.success("Job description marked as inactive!")
                                st.rerun()
                        
                        with col_actions2:
                            if st.button("Delete Job Description", key="delete_btn"):
                                # Remove file and update metadata
                                os.remove(jd_path)
                                jd_data = jd_data[jd_data["filename"] != selected_jd]
                                jd_data.to_csv("uploads/job_descriptions/metadata.csv", index=False)
                                st.success("Job description deleted successfully!")
                                st.rerun()
        else:
            st.info("No job descriptions match the selected filters.")
    else:
        st.info("No job descriptions uploaded yet. Use the form to upload your first job description.")