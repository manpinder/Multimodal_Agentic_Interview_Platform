from tavily import TavilyClient
from core.api_key import tavily_api

def get_company_context_tavily(company_name: str) -> str:
    query = f'"{company_name}" AND ("tech stack" OR "engineering culture" OR "interview process" OR "recent news" OR "hiring process" OR "ongoing projects")'
    
    try:    
        tavily_client = TavilyClient(api_key=tavily_api)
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
