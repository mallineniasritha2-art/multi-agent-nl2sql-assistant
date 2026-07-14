from app.services.llm import llm
from app.prompts.explainer_prompt import EXPLAINER_PROMPT

def explain(question: str, sql: str, rows: list) -> str:
    """
    Translates raw database rows into a clear, natural English summary.
    """
    total_rows = len(rows)
    # Keep sample data limited to first 5 rows to fit context window
    sample_rows = rows[:5]
    
    prompt = EXPLAINER_PROMPT.format(
        question=question,
        sql=sql,
        total_rows=total_rows,
        sample_rows=str(sample_rows)
    )
    
    response = llm.invoke(prompt)
    return response.content.strip()