SCHEMA_SELECTOR_PROMPT = """
You are an expert database schema selector.
Your job is to analyze a user's natural language question and an execution plan, and determine which database tables are necessary to write the SQL query.

Available tables:
{available_tables}

User Question:
{question}

Execution Plan:
{plan}

Instructions:
1. Identify only the database tables that are needed. Be conservative but ensure all join tables are included.
2. Return ONLY a valid JSON array of strings representing the table names.
3. No markdown code blocks (e.g. do NOT wrap in ```json), no formatting, no extra text.

Example Output:
["Customers", "Orders", "OrderItems"]
"""
