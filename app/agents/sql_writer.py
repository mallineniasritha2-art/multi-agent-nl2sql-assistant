from app.services.llm import llm
from app.prompts.writer_prompt import WRITER_PROMPT

def sql_writer(question: str, plan: str, schema: dict, error_feedback: str = None, previous_sql: str = None) -> str:
    """
    Generates a PostgreSQL SELECT query based on the question, plan, schema subset,
    and optional error feedback from previous attempts.
    """
    # Format the schema context as a readable string
    schema_context = ""
    for table_name, schema_text in schema.items():
        schema_context += f"Table: {table_name}\nColumns:\n{schema_text.strip()}\n\n"
        
    # Format error feedback context if provided
    if error_feedback and previous_sql:
        error_feedback_context = f"""
### Previous Execution Attempt:
SQL Query: {previous_sql}
Error: {error_feedback}

Please review the error and fix it in your new query. Keep the query aligned with the provided schema.
"""
    else:
        error_feedback_context = ""
        
    # Construct the final prompt
    prompt = WRITER_PROMPT.format(
        schema_context=schema_context.strip(),
        question=question,
        plan=plan,
        error_feedback_context=error_feedback_context
    )
    
    response = llm.invoke(prompt)
    sql = response.content.strip()
    
    # Strip any markdown backticks in case LLM output wraps the code block
    sql = sql.replace("```sql", "")
    sql = sql.replace("```", "")
    
    return sql.strip()