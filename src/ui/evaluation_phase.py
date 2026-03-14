import streamlit as st
import asyncio
from agents.evaluator import run_consensus_pipeline

def render_evaluation_phase():
    st.header("Consensus Assessment Report")
    with st.spinner("Multi-agent panel is analyzing your responses concurrently. Please wait..."):
        report = asyncio.run(
            run_consensus_pipeline(
                st.session_state.interview_log,
                st.session_state.job_title,
                st.session_state.company,
                st.session_state.company_context,
                st.session_state.resume_text,
                st.session_state.interview_type
            )
        )
        
        st.metric(label="Final Consensus Decision", value=report.hire_decision)
        st.write(report.executive_summary)
        
        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Strengths")
            for strength in report.strengths:
                st.markdown(f"- {strength}")
        with col2:
            st.subheader("Areas for Improvement")
            for area in report.areas_for_improvement:
                st.markdown(f"- {area}")
                
        st.divider()
        st.subheader("Specialized Agent Feedback")
        for feedback in report.agent_specific_feedback:
            with st.expander(f"View {feedback.agent_name} Report"):
                st.write(feedback.feedback)
                
    if st.button("Start New Interview", type="primary"):
        st.session_state.clear()
        st.rerun()