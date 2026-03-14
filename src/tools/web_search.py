import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv("keys.env")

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
