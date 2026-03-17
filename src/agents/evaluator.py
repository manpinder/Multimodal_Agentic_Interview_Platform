from agno.agent import Agent
from agno.team import Team
from agno.models.openai import OpenAIChat
from core.api_key import openai_api
from models.schemas import InterviewEvaluation

openai_client = OpenAIChat(id="gpt-4o", api_key=openai_api)

def run_consensus_pipeline_agno(interview_log, job_title, company, company_context, job_responsibilities, resume_text, interview_type):
    formatted_transcript = "\n".join([f"{entry['question'].upper()}: {entry['answer']}" for entry in interview_log])

    base_context = f"""
    CRITICAL EVALUATION DIRECTIVE:
    You must evaluate this candidate using a strict 70/30 weighting split:
    - 70% Importance: The Interview Transcript (their actual answers, communication, and demonstrated knowledge).
    - 30% Importance: The Candidate's Resume (background context and stated experience).
    
    Do NOT give the candidate a positive rating just because their resume is impressive. If their interview answers are short, lack detail, or fail to demonstrate the skills listed on their resume, the evaluation MUST reflect a negative outcome.
    
    Job Title: {job_title}
    Company: {company}
    Interview Type: {interview_type}

    Job Responsibilities:
    {job_responsibilities}
    
    Candidate Resume:
    {resume_text}
    
    Company Context:
    {company_context}
    
    Interview Transcript:
    {formatted_transcript}
    """

    communication_agent = Agent(
        name="Communication Coach",
        role="Grade the candidate exclusively on clarity, conciseness, narrative structure, and STAR method usage.",
        model=openai_client
    )

    technical_agent = Agent(
        name="Technical Architect",
        role="Grade the candidate exclusively on technical accuracy, logical soundness, and depth of technical knowledge. Identify hallucinations.",
        model=openai_client
    )

    code_quality_agent = Agent(
        name="Code Quality Expert",
        role="Grade the candidate exclusively on algorithmic efficiency, software engineering best practices, and optimization.",
        model=openai_client
    )

    culture_agent = Agent(
        name="Culture Fit Agent",
        role="Grade the candidate exclusively on adaptability, problem-solving mindset, and alignment with the provided Company Context.",
        model=openai_client
    )

    eq_agent = Agent(
        name="EQ Specialist",
        role="Grade the candidate exclusively on empathy, stakeholder management, and their approach to resolving professional conflicts.",
        model=openai_client
    )

    team_members = [communication_agent]

    if interview_type == "Technical" or interview_type == "System Design":
        team_members.extend([technical_agent, code_quality_agent])
    else:
        team_members.extend([culture_agent, eq_agent]) 

    lead_manager_agent = Team(
        name="Lead Hiring Manager",
        members=team_members,
        model=openai_client,
        output_schema=InterviewEvaluation,
        instructions=[
            "Delegate the transcript analysis to your team members.",
            "Synthesize their independent feedback into a cohesive final report.",
            "Resolve any conflicting feedback.",
            "Provide a clear hire recommendation based on the consensus."
            "CRITICAL RULE: Enforce the 70/30 evaluation split. 70% of your final decision MUST be based on the candidate's actual interview answers, and only 30% on their resume."
        ]
    )

    response = lead_manager_agent.run(base_context)
    return response.content