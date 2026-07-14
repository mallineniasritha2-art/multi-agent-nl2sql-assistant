import re
from app.services.llm import llm
from app.prompts.validator_prompt import VALIDATOR_PROMPT

def validate_sql(sql: str, schema: dict) -> tuple[bool, str]:
    """
    Validates the generated SQL query for security safety (read-only SELECT only)
    and schema alignment.
    Returns:
        (is_valid: bool, error_message: str)
    """
    sql_stripped = sql.strip()
    if not sql_stripped:
        return False, "Generated SQL query is empty."
        
    # Rule 1: Strict read-only query checks using regex for safety
    # Check for forbidden words on word boundaries to avoid false positives (e.g. "update_date" columns)
    forbidden_keywords = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "CREATE", "GRANT", "REVOKE", "REPLACE"]
    sql_upper = sql_stripped.upper()
    for keyword in forbidden_keywords:
        pattern = rf"\b{keyword}\b"
        if re.search(pattern, sql_upper):
            return False, f"Security violation: The query contains a forbidden write/modification operation keyword: '{keyword}'."
            
    # Rule 2: Query must start with SELECT (optionally preceded by WITH)
    # Check if SELECT or WITH is present
    if not (sql_upper.startswith("SELECT") or sql_upper.startswith("WITH")):
        return False, "Security violation: The query must start with a SELECT or WITH statement."
        
    # Rule 3: Use LLM for semantic validation (table/column matching)
    schema_context = ""
    for table_name, schema_text in schema.items():
        schema_context += f"Table: {table_name}\nColumns:\n{schema_text.strip()}\n\n"
        
    prompt = VALIDATOR_PROMPT.format(
        schema_context=schema_context.strip(),
        sql_query=sql_stripped
    )
    
    try:
        import json
        response = llm.invoke(prompt)
        content = response.content.strip()
        
        # Clean and extract JSON using regex in case LLM outputs markdown blocks
        json_match = re.search(r"\{.*\}", content, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group(0))
        else:
            data = json.loads(content)
            
        is_valid = data.get("valid", False)
        feedback = data.get("feedback", "")
        
        if is_valid:
            return True, ""
        else:
            if not feedback:
                feedback = "SQL query did not pass validation checks."
            return False, feedback
    except Exception as e:
        print(f"⚠️ Validator JSON parse failed or LLM failure: {e}. Falling back to syntax rule validation.")
        return True, ""