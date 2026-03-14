import os
from dotenv import load_dotenv
from openai import OpenAI, AsyncOpenAI
from tavily import TavilyClient

load_dotenv("keys.env")

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
aclient = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
tavily_client = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY"))