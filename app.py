import streamlit as st
from openai import OpenAI
import PyPDF2
import io
import os
import json
from audio_recorder_streamlit import audio_recorder
from dotenv import load_dotenv
from ddgs import DDGS
from tavily import TavilyClient

load_dotenv("keys.env")

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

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

def extract_text_from_pdf(uploaded_file):
    reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def get_company_context(company_name: str) -> str:
    tavily_client = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY"))
    query = f'"{company_name}" AND ("tech stack" OR "engineering culture" OR "interview process" OR "recent news")'
    
    response = tavily_client.search(
        query=query,
        search_depth="advanced",
        max_results=10,
        include_raw_content=False
    )
    
    context = ""
    target_company = company_name.lower()

    for result in response.get("results", []):
        text = result.get("content") or result.get("snippet") or ""
        
        if text.strip() and text.strip().lower() != "none":
            if target_company in text.lower():
                context += f"Source: {result.get('url')}\n"
                context += f"Content: {text}\n\n"
            
    return context if context else "No recent context found."

# def get_company_context(company):
#     try:
#         with DDGS() as ddgs:
#             results = ddgs.text(f"{company} engineering blog recent news tech stack", max_results=3)
#             context = "\n".join([r['body'] for r in results])
#         return context
#     except Exception:
#         return "No recent context found."

# def generate_questions(company, job_title, interview_type, specific_focus, num_questions, job_responsibilities, resume_text, company_context):
#     focus_instruction = f"Focus the questions specifically on: {specific_focus}." if specific_focus else ""
    
#     prompt = f"""You are an expert technical interviewer for {company}.
#     The candidate is applying for the {job_title} role.

#     Job Responsibilities:
#     {job_responsibilities}
    
#     Candidate Resume:
#     {resume_text}
    
#     Recent Company Context:
#     {company_context}
    
#     Generate exactly {num_questions} {interview_type} interview questions. Integrate the company context into the questions where applicable.
#     {focus_instruction}
    
#     Output the result strictly as a JSON object with a single key "questions" containing an array of strings."""
    
#     print(prompt)

#     response = client.chat.completions.create(
#         model="gpt-4o",
#         messages=[{"role": "user", "content": prompt}],
#         response_format={"type": "json_object"}
#     )
    
#     data = json.loads(response.choices[0].message.content)
#     return data.get("questions", [])

def generate_initial_question(company, job_title, interview_type, specific_focus, resume_text, company_context):
    focus_instruction = f"Focus the question specifically on: {specific_focus}." if specific_focus else ""
    
    prompt = f"""You are an expert technical interviewer for {company}.
    The candidate is applying for the {job_title} role.
    
    Candidate Resume:
    {resume_text}
    
    Recent Company Context:
    {company_context}
    
    Generate the first {interview_type} interview question. Integrate the company context where applicable.
    {focus_instruction}
    
    Output the result strictly as a JSON object with a single key "question" containing the string."""
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    
    data = json.loads(response.choices[0].message.content)
    return data.get("question", "Could you walk me through your background?")

def generate_dynamic_question(company, job_title, interview_type, resume_text, company_context, interview_log, current_q, total_q):
    log_text = ""
    for item in interview_log:
        log_text += f"Interviewer: {item['question']}\nCandidate: {item['answer']}\n\n"
        
    prompt = f"""You are an expert technical interviewer for {company}.
    The candidate is applying for the {job_title} role.
    
    Candidate Resume:
    {resume_text}
    
    Company Context:
    {company_context}
    
    Interview Transcript So Far:
    {log_text}
    
    You are currently generating question {current_q + 1} of {total_q}.
    
    Analyze the candidate's last answer. 
    If the answer lacks technical depth, generate a probing follow-up question directly related to their previous statement. For example, if they mentioned building a RAG architecture using LangChain and Qdrant, ask them to explain their embedding strategy or vector retrieval metrics. If they mentioned implementing a Transformer, ask them to detail the self-attention mechanism.
    If the answer was comprehensive, generate a completely new {interview_type} question.
    
    Output the result strictly as a JSON object with a single key "question" containing the string."""
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    
    data = json.loads(response.choices[0].message.content)
    return data.get("question", "Let us move on to the next topic.")

def text_to_speech(text):
    response = client.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=text
    )
    return response.content

def transcribe_audio(audio_bytes):
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = "recording.wav"
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file
    )
    return transcript.text

def evaluate_interview():
    log_text = ""
    for item in st.session_state.interview_log:
        log_text += f"Q: {item['question']}\nA: {item['answer']}\n\n"
        
    prompt = f"""You are an expert technical evaluator.
    Review the following interview transcript for a {st.session_state.job_title} position at {st.session_state.company}.
    
    Candidate Resume:
    {st.session_state.resume_text}
    
    Interview Transcript:
    {log_text}
    
    Provide a formal, detailed evaluation report. Assess technical accuracy, communication clarity, and alignment with the role. Provide actionable feedback for each answer."""
    
    print(prompt)

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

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
            st.session_state.resume_text = extract_text_from_pdf(resume_file)
            st.session_state.total_questions = num_questions
            
            with st.spinner("Extracting company context and generating initial question..."):
                company_context = get_company_context(company)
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
            
    st.write("Click the microphone to start recording. **Click it again to stop.**")
    
    audio_bytes = audio_recorder(key=f"audio_recorder_{current_q_index}")
    
    if audio_bytes and audio_bytes != st.session_state.last_audio:
        st.session_state.last_audio = audio_bytes
        with st.spinner("Transcribing response..."):
            st.session_state.current_transcript = transcribe_audio(audio_bytes)
            
    if st.session_state.current_transcript:
        st.success("Response recorded.")
        st.write(f"**Your Answer:** {st.session_state.current_transcript}")
        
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
                with st.spinner("Analyzing response and generating next question..."):
                    next_q = generate_dynamic_question(
                        st.session_state.company,
                        st.session_state.job_title,
                        "Technical",
                        st.session_state.resume_text,
                        st.session_state.company_context,
                        st.session_state.interview_log,
                        st.session_state.current_index,
                        total_q
                    )
                    st.session_state.questions.append(next_q)
            else:
                st.session_state.phase = "evaluation"
                
            st.rerun()

def render_evaluation_phase():
    st.header("Interview Assessment Report")
    with st.spinner("Analyzing responses and generating feedback..."):
        report = evaluate_interview()
        st.markdown(report)
        
    if st.button("Start New Interview"):
        st.session_state.clear()
        st.rerun()

def main():
    st.title("AI Interview Simulator")
    initialize_state()
    
    if st.session_state.phase == "setup":
        render_setup_phase()
    elif st.session_state.phase == "interview":
        render_interview_phase()
    elif st.session_state.phase == "evaluation":
        render_evaluation_phase()

if __name__ == "__main__":
    main()