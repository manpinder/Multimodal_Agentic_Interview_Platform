import streamlit as st

def initialize_state():
    if "phase" not in st.session_state:
        st.session_state.phase = "setup"
    if "questions" not in st.session_state:
        st.session_state.questions = []
    if "current_index" not in st.session_state:
        st.session_state.current_index = 0
    if "interview_log" not in st.session_state:
        st.session_state.interview_log = []
    if "resume_text" not in st.session_state:
        st.session_state.resume_text = ""
    if "job_title" not in st.session_state:
        st.session_state.job_title = ""
    if "company" not in st.session_state:
        st.session_state.company = ""
    if "audio_played" not in st.session_state:
        st.session_state.audio_played = False
    if "last_audio" not in st.session_state:
        st.session_state.last_audio = None
    if "current_transcript" not in st.session_state:
        st.session_state.current_transcript = None
    if "interview_type" not in st.session_state:
        st.session_state.interview_type = "Technical"
    if "total_questions" not in st.session_state:
        st.session_state.total_questions = 3
    if "company_context" not in st.session_state:
        st.session_state.company_context = ""