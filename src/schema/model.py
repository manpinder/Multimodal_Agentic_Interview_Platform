from pydantic import BaseModel, Field
from typing import List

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