import streamlit as st
from ui.initialize_phase import initialize_session_state
from ui.setup_phase import render_setup_phase
from ui.interview_phase import render_interview_phase
from ui.evaluation_phase import render_evaluation_phase

def main():
    st.set_page_config(page_title="Agentic AI Interview Platform")
    initialize_session_state()

    if st.session_state.phase == "setup":
        render_setup_phase()
    elif st.session_state.phase == "interview":
        render_interview_phase()
    elif st.session_state.phase == "evaluation":
        render_evaluation_phase()

if __name__ == "__main__":
    main()