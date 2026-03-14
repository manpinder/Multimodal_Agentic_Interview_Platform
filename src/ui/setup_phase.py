import streamlit as st
from utils.document_parser import extract_text_from_pdf
from tools.web_search import get_company_context_tavily
from agents.question_generator import generate_initial_question

def render_setup_phase():
    st.subheader("Interview Configuration")
    col1, col2 = st.columns(2)
    with col1:
        company = st.text_input("Target Company")
        job_title = st.text_input("Job Title")
    with col2:
        interview_type = st.selectbox("Interview Type", ["Technical", "Behavioral", "System Design", "Leadership"])
        num_questions = st.slider("Number of Questions", 1, 5, 3)
        
    specific_focus = st.text_input("Specific Topic Focus (Optional)")
    resume_file = st.file_uploader("Upload Resume", type=['pdf'])
    
    if st.button("Start Interview", type="primary"):
        if company and job_title and resume_file:
            st.session_state.company = company
            st.session_state.job_title = job_title
            st.session_state.interview_type = interview_type
            st.session_state.resume_text = extract_text_from_pdf(resume_file)
            st.session_state.total_questions = num_questions
            
            with st.spinner("Extracting company context and generating initial question..."):
                company_context = get_company_context_tavily(company, job_title)
                st.session_state.company_context = company_context
                
                initial_q = generate_initial_question(
                    company, 
                    job_title, 
                    interview_type, 
                    specific_focus, 
                    st.session_state.resume_text,
                    company_context
                )
                
                st.session_state.questions = [initial_q]
                st.session_state.phase = "interview"
                st.rerun()