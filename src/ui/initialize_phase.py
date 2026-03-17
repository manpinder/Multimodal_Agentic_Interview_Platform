import streamlit as st

def initialize_session_state():
    if "phase" not in st.session_state:
        st.session_state.phase = "setup"
    if "questions" not in st.session_state:
        st.session_state.questions = []
    if "current_index" not in st.session_state:
        st.session_state.current_index = 0
    if "interview_log" not in st.session_state:
        st.session_state.interview_log = []
    if "audio_played" not in st.session_state:
        st.session_state.audio_played = False
    if "last_audio" not in st.session_state:
        st.session_state.last_audio = None
    if "current_transcript" not in st.session_state:
        st.session_state.current_transcript = None
    if "final_report" not in st.session_state:
        st.session_state.final_report = None
    if "pdf_bytes" not in st.session_state:
        st.session_state.pdf_bytes = None