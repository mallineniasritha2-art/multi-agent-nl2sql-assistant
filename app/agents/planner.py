from app.services.llm import llm
from app.prompts.planner_prompt import PLANNER_PROMPT

def planner(question: str) -> str:
    """
    Analyzes the user question and returns a step-by-step query plan.
    """
    prompt = f"""{PLANNER_PROMPT}

Question:
{question}
"""
    response = llm.invoke(prompt)
    return response.content.strip()