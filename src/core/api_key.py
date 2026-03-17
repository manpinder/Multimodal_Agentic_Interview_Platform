import os
from dotenv import load_dotenv

load_dotenv()

openai_api = os.environ.get("OPENAI_API_KEY")
tavily_api = os.environ.get("TAVILY_API_KEY")