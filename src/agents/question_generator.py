from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.tavily import TavilyTools
from models.schemas import InterviewQuestion
from agno.db.sqlite import SqliteDb
from core.api_key import tavily_api, openai_api

interviewer_agent = Agent(
    model=OpenAIChat(id="gpt-4o", api_key=openai_api),
    tools=[TavilyTools(api_key=tavily_api)],
    output_schema=InterviewQuestion,
    db=SqliteDb(db_file="interview_session.db"),
    add_history_to_context=True,
    num_history_runs=3,
)

def get_interview_directives(interview_type):
    if "Technical" in interview_type:
        return "DIRECTIVE: You are a strict, elite Technical Lead. Ask highly complex, deep-dive technical questions. Focus on architecture, algorithmic complexity, framework internals, and edge cases. Challenge the candidate's technical decisions. Do NOT ask generic introductory questions."
    elif "Behavioral" in interview_type:
        return "DIRECTIVE: You are a rigorous HR Manager. Probe deeply into behavioral psychology using the STAR method. Ask about past failures, difficult team dynamics, and conflict resolution constraints."
    else:
        return f"DIRECTIVE: Ask highly specific, advanced questions tailored strictly to a {interview_type} interview."

def generate_initial_question_agno(company, job_title, interview_type, job_responsibilities, specific_focus, resume_text, company_context):
    directive = get_interview_directives(interview_type)
    focus = f"Focus specifically on: {specific_focus}." if specific_focus else "Start with a challenging, domain-specific question based on their resume."
    interviewer_agent.system_prompt = f"You are an expert {interview_type} interviewer for {company} hiring a {job_title}."
 
    prompt = f"""
    {directive}
    
    Job Responsibilities:
    {job_responsibilities}

    Candidate Resume:
    {resume_text}
    
    Company Context:
    {company_context}
    
    {focus}
    Generate the VERY FIRST interview question. Make it highly specific to their resume and the role. 
    Output ONLY the exact text of the question.
    """
    
    response = interviewer_agent.run(prompt, session_id="current_interview")
    return response.content.question

def generate_dynamic_question_agno(company, job_title, interview_type, job_responsibilities, resume_text, company_context, candidate_answer):
    directive = get_interview_directives(interview_type)
    interviewer_agent.system_prompt = f"You are an expert {interview_type} interviewer for {company} hiring a {job_title}."
    
    prompt = f"""
    {directive}
    
    Job Responsibilities:
    {job_responsibilities}

    Candidate Resume:
    {resume_text}
    
    Company Context:
    {company_context}
    
    Analyze the candidate's last answer using this exact sequence:
    1. Identify: Did the candidate name any specific software, language, framework, or methodology?
    2. Verify: If YES, you MUST execute the Tavily tool to fact-check their claim or find advanced edge-cases about that technology.
    3. Generate: Based on the verification, generate a highly specific probing follow-up question or if the answer was satisfactory, move to a different topic.
    
    Candidate's Answer:
    "{candidate_answer}"
    
    Output ONLY the exact text of the next question.
    """
    
    response = interviewer_agent.run(prompt, session_id="current_interview")
    return response.content.question