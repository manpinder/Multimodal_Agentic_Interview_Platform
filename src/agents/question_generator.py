import json
import os
from dotenv import load_dotenv
from openai import OpenAI
from schema.model import InterviewQuestion
from tools.web_search import search_technical_documentation

load_dotenv("keys.env")

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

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
