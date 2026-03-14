import streamlit as st
from openai import OpenAI, AsyncOpenAI
import PyPDF2
import io
import json
import os
import asyncio
from audio_recorder_streamlit import audio_recorder
from dotenv import load_dotenv
from tavily import TavilyClient
from pydantic import BaseModel, Field
from typing import List

load_dotenv("keys.env")

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
aclient = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

class InterviewQuestion(BaseModel):
    question: str

class AgentFeedback(BaseModel):
    agent_name: str
    feedback: str

class InterviewEvaluation(BaseModel):
    hire_decision: str = Field(description="Strictly one of: Strong Hire, Hire, Leaning Hire, Leaning No Hire, No Hire")
    executive_summary: str
    strengths: List[str]
    areas_for_improvement: List[str]
    agent_specific_feedback: List[AgentFeedback]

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

def extract_text_from_pdf(uploaded_file):
    reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def get_company_context_tavily(company_name: str, job_title: str) -> str:
    tavily_client = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY"))
    query = f'"{company_name}" AND ("tech stack" OR "engineering culture" OR "interview process" OR "recent news")'
    
    try:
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
        
    except Exception:
        return "No recent context found."

def generate_initial_question(company, job_title, interview_type, specific_focus, resume_text, company_context):
    focus_instruction = f"Focus the question specifically on: {specific_focus}." if specific_focus else ""
    
    prompt = f"""You are an expert {interview_type} interviewer for {company}.
    The candidate is applying for the {job_title} role.
    Candidate Resume:
    {resume_text}
    Recent Company Context:
    {company_context}
    
    Generate the first {interview_type} interview question. Integrate the company context where applicable.
    {focus_instruction}
    
    CRITICAL FORMATTING RULES:
    - Output ONLY the exact text of the question to be spoken to the candidate.
    - DO NOT include prefixes like "Interviewer:", "Question 1:", or conversational filler.
    - DO NOT instruct the candidate on how to format their answer or explicitly mention frameworks like the "STAR method"."""
    
    response = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format=InterviewQuestion
    )
    return response.choices[0].message.parsed.question

def search_technical_documentation(query: str) -> str:
    tavily_client = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY"))
    try:
        response = tavily_client.search(
            query=f"official documentation {query}",
            search_depth="advanced",
            max_results=2,
            include_raw_content=False
        )
        context = ""
        for result in response.get("results", []):
            context += f"Source: {result.get('url')}\nContent: {result.get('content')}\n\n"
        return context if context else "No relevant documentation found."
    except Exception:
        return "Documentation search failed."

def generate_dynamic_question(company, job_title, interview_type, resume_text, company_context, interview_log, current_q, total_q, status_container=None):
    log_text = ""
    for item in interview_log:
        log_text += f"Interviewer: {item['question']}\nCandidate: {item['answer']}\n\n"
        
    if interview_type in ["Technical", "System Design"]:
        probe_instruction = "If the answer lacks technical depth, generate a probing follow-up question directly related to their previous technical statement."
    elif interview_type == "Behavioral":
        probe_instruction = "If the answer lacks behavioral depth, generate a probing follow-up asking for those details."
    else:
        probe_instruction = "If the answer lacks leadership depth, generate a probing follow-up asking for those specific details."

    system_prompt = f"""You are an expert {interview_type} interviewer for {company}.
    The candidate is applying for the {job_title} role.
    Candidate Resume:
    {resume_text}
    Company Context:
    {company_context}
    
    Task:
    Analyze the candidate's last answer. 
    {probe_instruction}
    If the candidate mentions specific technologies, you must use the search_technical_documentation tool to verify their claims before formulating your question.
    If the answer was comprehensive, generate a completely new {interview_type} question.
    
    CRITICAL FORMATTING RULES:
    - Output ONLY the exact text of the question to be spoken to the candidate.
    - DO NOT include prefixes like "Interviewer:", "Question:", or "Candidate:".
    - DO NOT include conversational filler or meta-commentary.
    - DO NOT instruct the candidate on how to format their answer."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Interview Transcript So Far:\n{log_text}\n\nYou are currently generating question {current_q + 1} of {total_q}."}
    ]

    tools = [
        {
            "type": "function",
            "function": {
                "name": "search_technical_documentation",
                "description": "Searches official documentation to verify candidate claims about frameworks, APIs, or architectural limits.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The specific technical concept to search."
                        }
                    },
                    "required": ["query"]
                }
            }
        }
    ]

    if status_container:
        status_container.write("Evaluating transcript...")

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    if response_message.tool_calls:
        messages.append(response_message)
        
        for tool_call in response_message.tool_calls:
            if tool_call.function.name == "search_technical_documentation":
                function_args = json.loads(tool_call.function.arguments)
                query = function_args.get("query")
                
                if status_container:
                    status_container.write(f"Executing search_technical_documentation tool...")
                    status_container.write(f"Querying: {query}")
                
                tool_result = search_technical_documentation(query=query)
                
                if status_container:
                    status_container.write("Ingesting retrieved documentation...")
                
                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": "search_technical_documentation",
                    "content": tool_result
                })

        if status_container:
            status_container.write("Formulating fact-checked follow-up question...")

        final_response = client.beta.chat.completions.parse(
            model="gpt-4o",
            messages=messages,
            response_format=InterviewQuestion
        )
        return final_response.choices[0].message.parsed.question
    else:
        if status_container:
            status_container.write("Formulating standard question...")

        final_response = client.beta.chat.completions.parse(
            model="gpt-4o",
            messages=messages,
            response_format=InterviewQuestion
        )
        return final_response.choices[0].message.parsed.question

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

async def fetch_evaluation(prompt):
    response = await aclient.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

async def run_consensus_pipeline():
    log_text = ""
    for item in st.session_state.interview_log:
        log_text += f"Interviewer: {item['question']}\nCandidate: {item['answer']}\n\n"
        
    base_context = f"""
    Job Title: {st.session_state.job_title}
    Company: {st.session_state.company}
    Company Context: {st.session_state.company_context}
    Candidate Resume: {st.session_state.resume_text}
    Interview Transcript:
    {log_text}
    """

    prompts = {}
    prompts["Communication Coach"] = f"""You are an Executive Communication Coach.
    Analyze the interview transcript. Grade the candidate exclusively on clarity, conciseness, and narrative structure.
    Determine if they effectively used the STAR method. Point out any rambling or unstructured thoughts.
    {base_context}"""

    if st.session_state.interview_type == "Technical":
        prompts["Technical Architect"] = f"""You are a strict Technical Architect Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on technical accuracy, logical soundness, and depth of technical knowledge.
        Identify any hallucinations or incorrect technical claims.
        {base_context}"""
        prompts["Code Quality & Optimization Expert"] = f"""You are a Code Quality Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on algorithmic efficiency, adherence to software engineering best practices, and performance optimization awareness.
        {base_context}"""

    elif st.session_state.interview_type == "Behavioral":
        prompts["Culture Fit Agent"] = f"""You are a Culture Fit and Adaptability Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on adaptability, problem-solving mindset, and alignment with the provided Company Context.
        {base_context}"""
        prompts["EQ & Conflict Resolution Specialist"] = f"""You are an Emotional Intelligence Specialist.
        Analyze the interview transcript. Grade the candidate exclusively on empathy, stakeholder management, and their approach to resolving professional conflicts.
        {base_context}"""

    elif st.session_state.interview_type == "System Design":
        prompts["Architecture & Scalability Specialist"] = f"""You are a System Architecture Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on architecture scalability, fault tolerance, API design, and component decoupling.
        {base_context}"""
        prompts["Data Systems & Storage Expert"] = f"""You are a Data Systems Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on database selection, schema design, caching strategies, and data pipeline efficiency.
        {base_context}"""

    elif st.session_state.interview_type == "Leadership":
        prompts["Strategic Vision Evaluator"] = f"""You are a Strategic Leadership Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on project execution, roadmap planning, and cross-functional goal alignment.
        {base_context}"""
        prompts["Mentorship & Team Dynamics Agent"] = f"""You are a Team Management Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on team building, mentorship, performance management, and resource allocation.
        {base_context}"""

    tasks = [fetch_evaluation(p) for p in prompts.values()]
    results = await asyncio.gather(*tasks)

    reports_compiled = ""
    for name, res in zip(prompts.keys(), results):
        reports_compiled += f"{name} Report:\n{res}\n\n"

    consensus_prompt = f"""You are the Lead Hiring Manager.
    Synthesize the following independent agent evaluations into a final, cohesive report for the candidate.
    Resolve any conflicting feedback. Provide a clear recommendation based on the consensus.
    {reports_compiled}"""

    response = await aclient.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[{"role": "user", "content": consensus_prompt}],
        response_format=InterviewEvaluation
    )
    return response.choices[0].message.parsed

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

def render_evaluation_phase():
    st.header("Consensus Assessment Report")
    with st.spinner("Multi-agent panel is analyzing your responses concurrently. Please wait..."):
        report = asyncio.run(run_consensus_pipeline())
        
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