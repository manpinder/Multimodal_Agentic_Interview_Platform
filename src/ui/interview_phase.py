import streamlit as st
from audio_recorder_streamlit import audio_recorder
from utils.audio_handler import text_to_speech, transcribe_audio
from agents.question_generator import generate_dynamic_question

def render_interview_phase():
    current_q_index = st.session_state.current_index
    total_q = st.session_state.total_questions
    
    col1, col2 = st.columns([0.8, 0.2])
    with col1:
        st.progress((current_q_index) / total_q)
    with col2:
        if st.button("Exit Interview", type="secondary"):
            st.session_state.clear()
            st.rerun()
            
    st.subheader(f"Question {current_q_index + 1} of {total_q}")
    
    current_question = st.session_state.questions[current_q_index]
    st.write(current_question)
    
    if not st.session_state.audio_played:
        with st.spinner("Generating audio..."):
            audio_data = text_to_speech(current_question)
            st.audio(audio_data, format="audio/mp3", autoplay=True)
            st.session_state.audio_played = True
            
    st.write("Click the microphone to start recording. Click it again to stop.")
    
    audio_bytes = audio_recorder(key=f"audio_recorder_{current_q_index}", pause_threshold=30.0)
    
    if audio_bytes and audio_bytes != st.session_state.last_audio:
        st.session_state.last_audio = audio_bytes
        with st.spinner("Transcribing response..."):
            st.session_state.current_transcript = transcribe_audio(audio_bytes)
            
    if st.session_state.current_transcript:
        st.success("Response recorded.")
        st.write(f"Your Answer: {st.session_state.current_transcript}")
        
        if st.button("Submit Answer and Proceed", type="primary"):
            st.session_state.interview_log.append({
                "question": current_question,
                "answer": st.session_state.current_transcript
            })
            
            st.session_state.current_index += 1
            st.session_state.audio_played = False
            st.session_state.last_audio = None
            st.session_state.current_transcript = None
            
            if st.session_state.current_index < total_q:
                with st.status("Agent processing routing decision...", expanded=True) as status:
                    next_q = generate_dynamic_question(
                        st.session_state.company,
                        st.session_state.job_title,
                        st.session_state.interview_type,
                        st.session_state.resume_text,
                        st.session_state.company_context,
                        st.session_state.interview_log,
                        st.session_state.current_index,
                        total_q,
                        status_container=status
                    )
                    st.session_state.questions.append(next_q)
                    status.update(label="Next question ready.", state="complete", expanded=False)
            else:
                st.session_state.phase = "evaluation"
            st.rerun()