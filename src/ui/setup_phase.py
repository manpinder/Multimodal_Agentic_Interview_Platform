import streamlit as st
from agents.question_generator import generate_initial_question_agno
from utils.document_parser import extract_text_from_pdf
from tools.web_search import get_company_context_tavily

def render_setup_phase():
    st.header("Configure Interview Simulation")

    col1, col2 = st.columns(2)
    with col1:
        company = st.text_input("Target Company")
        job_title = st.text_input("Job Title")
    with col2:
        interview_type = st.selectbox("Interview Type", ["Technical", "Behavioral", "System Design", "Leadership"])
        total_questions = st.slider("Number of Questions", min_value=1, max_value=10, value=3)
    
    job_responsibilities = st.text_input("Job Responsibilities")
    specific_focus = st.text_input("Specific Focus Area (Optional)")
    uploaded_file = st.file_uploader("Upload Resume", type=["pdf"], max_upload_size=5)
    
    if st.button("Start Interview", type="primary"):
        if company and job_title and job_responsibilities and uploaded_file:
            resume_text = ""
            if uploaded_file is not None:
                resume_text = extract_text_from_pdf(uploaded_file)
                
            st.session_state.company = company
            st.session_state.job_title = job_title
            st.session_state.interview_type = interview_type
            st.session_state.job_responsibilities = job_responsibilities
            st.session_state.specific_focus = specific_focus
            st.session_state.total_questions = total_questions
            st.session_state.resume_text = resume_text
            
            with st.spinner(f"Researching about {st.session_state.company} and starting interview session..."):
                st.session_state.company_context = get_company_context_tavily(st.session_state.company)
                initial_q = generate_initial_question_agno(
                    st.session_state.company, 
                    st.session_state.job_title, 
                    st.session_state.interview_type, 
                    st.session_state.job_responsibilities,
                    st.session_state.specific_focus, 
                    st.session_state.resume_text,
                    st.session_state.company_context
                )
                
                st.session_state.questions = [initial_q]
                st.session_state.phase = "interview"
                st.rerun()