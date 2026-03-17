import os
import streamlit as st
from fpdf import FPDF
from agents.evaluator import run_consensus_pipeline_agno

def reset_interview():
    st.session_state.clear()
    if os.path.exists("interview_sessions.db"):
        try:
            os.remove("interview_sessions.db")
        except PermissionError:
            pass
    st.session_state.phase = "setup"

def clean_text(text):
    if not text:
        return ""
    text = text.replace('\u2018', "'").replace('\u2019', "'")
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    text = text.replace('\u2013', '-').replace('\u2014', '-')
    text = text.replace('\u2022', '-')
    
    text = text.replace('\r', '')
    text = text.encode('ascii', 'ignore').decode('ascii')
    return text.strip()

def create_pdf_report(report, company_name):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    w = pdf.epw 
    
    pdf.set_font("Arial", style="B", size=16)
    pdf.cell(w, 10, clean_text(f"Interview Assessment: {company_name}"), new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(5)
    
    pdf.set_font("Arial", style="B", size=12)
    pdf.cell(w, 8, clean_text(f"Final Consensus Decision: {report.hire_decision}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    
    pdf.set_font("Arial", style="B", size=12)
    pdf.cell(w, 8, "Executive Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(w, 6, clean_text(report.executive_summary), new_x="LMARGIN", new_y="NEXT", align="L")
    pdf.ln(5)
    
    pdf.set_font("Arial", style="B", size=12)
    pdf.cell(w, 8, "Core Strengths", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", size=11)
    for strength in report.strengths:
        pdf.multi_cell(w, 6, clean_text(f"- {strength}"), new_x="LMARGIN", new_y="NEXT", align="L")
    pdf.ln(5)
    
    pdf.set_font("Arial", style="B", size=12)
    pdf.cell(w, 8, "Areas for Improvement", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", size=11)
    for area in report.areas_for_improvement:
        pdf.multi_cell(w, 6, clean_text(f"- {area}"), new_x="LMARGIN", new_y="NEXT", align="L")
    pdf.ln(5)
    
    pdf.set_font("Arial", style="B", size=14)
    pdf.cell(w, 10, "Detailed Panel Feedback", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    
    for feedback in report.agent_specific_feedback:
        pdf.set_font("Arial", style="B", size=12)
        pdf.cell(w, 8, clean_text(f"Agent: {feedback.agent_name}"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Arial", size=11)
        pdf.multi_cell(w, 6, clean_text(feedback.feedback), new_x="LMARGIN", new_y="NEXT", align="L")
        pdf.ln(5)
        
    return bytes(pdf.output())

def render_evaluation_phase():
    st.header("Consensus Assessment Report")
    
    if st.session_state.final_report is None:
        with st.spinner("Multi-agent evaluation panel is analyzing your responses concurrently and generating report..."):
            st.session_state.final_report = run_consensus_pipeline_agno(
                st.session_state.interview_log,
                st.session_state.job_title,
                st.session_state.company,
                st.session_state.company_context,
                st.session_state.job_responsibilities,
                st.session_state.resume_text,
                st.session_state.interview_type
            )
            
    report = st.session_state.final_report

    if st.session_state.pdf_bytes is None and report is not None:
        st.session_state.pdf_bytes = create_pdf_report(report, st.session_state.company)
        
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
            
    st.divider()
    
    col_btn1, col_btn2 = st.columns([0.3, 0.7])
    with col_btn1:
        if st.session_state.pdf_bytes is not None:
            st.download_button(
                label="📄 Download PDF Report",
                data=st.session_state.pdf_bytes,
                file_name=f"{st.session_state.company}_Interview_Report.pdf",
                mime="application/pdf",
                type="secondary"
            )
            
    with col_btn2:
        st.button("Start New Interview", type="primary", on_click=reset_interview)