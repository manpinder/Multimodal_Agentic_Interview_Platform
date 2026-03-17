from pydantic import BaseModel, Field
from typing import List

class InterviewQuestion(BaseModel):
    question: str = Field(description="The exact text of the interview question to be spoken.")

class AgentFeedback(BaseModel):
    agent_name: str
    feedback: str

class InterviewEvaluation(BaseModel):
    hire_decision: str = Field(description="Final consensus decision: Strong Hire, Hire, Leaning Hire, Leaning No Hire, or No Hire.")
    executive_summary: str = Field(description="A paragraph summarizing the candidate's overall performance.")
    strengths: List[str] = Field(description="List of core strengths identified by the panel.")
    areas_for_improvement: List[str] = Field(description="List of weaknesses or areas for growth.")
    agent_specific_feedback: List[AgentFeedback] = Field(description="Detailed reports from each specialized agent.")