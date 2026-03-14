import os
import asyncio
from dotenv import load_dotenv
from openai import AsyncOpenAI
from schema.model import InterviewEvaluation

load_dotenv("keys.env")

aclient = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

async def fetch_evaluation(prompt):
    response = await aclient.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

async def run_consensus_pipeline(interview_log, job_title, company, company_context, resume_text, interview_type):
    log_text = ""
    for item in interview_log:
        log_text += f"Interviewer: {item['question']}\nCandidate: {item['answer']}\n\n"
        
    base_context = f"""
    Job Title: {job_title}
    Company: {company}
    Company Context: {company_context}
    Candidate Resume: {resume_text}
    Interview Transcript:
    {log_text}
    """

    prompts = {}
    prompts["Communication Coach"] = f"""You are an Executive Communication Coach.
    Analyze the interview transcript. Grade the candidate exclusively on clarity, conciseness, and narrative structure.
    Determine if they effectively used the STAR method. Point out any rambling or unstructured thoughts.
    {base_context}"""

    if interview_type == "Technical":
        prompts["Technical Architect"] = f"""You are a strict Technical Architect Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on technical accuracy, logical soundness, and depth of technical knowledge.
        Identify any hallucinations or incorrect technical claims.
        {base_context}"""
        prompts["Code Quality & Optimization Expert"] = f"""You are a Code Quality Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on algorithmic efficiency, adherence to software engineering best practices, and performance optimization awareness.
        {base_context}"""

    elif interview_type == "Behavioral":
        prompts["Culture Fit Agent"] = f"""You are a Culture Fit and Adaptability Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on adaptability, problem-solving mindset, and alignment with the provided Company Context.
        {base_context}"""
        prompts["EQ & Conflict Resolution Specialist"] = f"""You are an Emotional Intelligence Specialist.
        Analyze the interview transcript. Grade the candidate exclusively on empathy, stakeholder management, and their approach to resolving professional conflicts.
        {base_context}"""

    elif interview_type == "System Design":
        prompts["Architecture & Scalability Specialist"] = f"""You are a System Architecture Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on architecture scalability, fault tolerance, API design, and component decoupling.
        {base_context}"""
        prompts["Data Systems & Storage Expert"] = f"""You are a Data Systems Evaluator.
        Analyze the interview transcript. Grade the candidate exclusively on database selection, schema design, caching strategies, and data pipeline efficiency.
        {base_context}"""

    elif interview_type == "Leadership":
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