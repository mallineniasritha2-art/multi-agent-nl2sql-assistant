import json
import re
from app.services.llm import llm
from app.database.schema import DATABASE_SCHEMA
from app.prompts.schema_selector_prompt import SCHEMA_SELECTOR_PROMPT

def select_schema(question: str, plan: str) -> dict:
    """
    Dynamically selects the subset of tables relevant to the user query and plan.
    Returns a dictionary matching database table names to their column schema definitions.
    """
    # Create the text representation of available tables
    available_tables = "\n".join([f"- {table}" for table in DATABASE_SCHEMA.keys()])
    
    # Format the prompt
    prompt = SCHEMA_SELECTOR_PROMPT.format(
        available_tables=available_tables,
        question=question,
        plan=plan
    )
    
    try:
        response = llm.invoke(prompt)
        content = response.content.strip()
        
        # Clean and extract JSON array using regex in case LLM outputs markdown blocks
        json_match = re.search(r"\[\s*\".*?\"\s*\]", content, re.DOTALL)
        if json_match:
            table_list = json.loads(json_match.group(0))
        else:
            table_list = json.loads(content)
    except Exception as e:
        print(f"⚠️ Schema Selector JSON parse failed: {e}. Falling back to keyword mapping.")
        # Graceful fallback: basic regex/keyword match
        table_list = []
        for table in DATABASE_SCHEMA.keys():
            if table.lower() in question.lower() or table.lower() in plan.lower():
                table_list.append(table)
                
    # Build the schema dict based on matched tables
    selected = {}
    for table_name in table_list:
        # Match table case-insensitively
        matched_key = next((k for k in DATABASE_SCHEMA.keys() if k.lower() == table_name.strip().lower()), None)
        if matched_key:
            selected[matched_key] = DATABASE_SCHEMA[matched_key]
            
    # Guarantee relationship resolution: if both Orders and Customers are involved but no Shipping/Payment, 
    # keep them as selected. If selected is empty, fall back to complete schema.
    if not selected:
        print("⚠️ No tables selected. Defaulting to complete schema.")
        selected = DATABASE_SCHEMA
        
    return selected