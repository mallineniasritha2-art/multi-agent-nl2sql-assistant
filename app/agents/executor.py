from app.database.db import get_connection

def execute_sql(sql_query: str) -> tuple[bool, list, str]:
    """
    Executes the validated SQL query on the PostgreSQL database.
    Returns:
        (success: bool, results: list[dict], error_message: str)
    """
    conn = None
    cur = None
    try:
        # Defense-in-depth safety: verify it's read-only before running
        sql_upper = sql_query.upper().strip()
        forbidden_keywords = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "CREATE", "GRANT", "REVOKE", "REPLACE"]
        import re
        for keyword in forbidden_keywords:
            if re.search(rf"\b{keyword}\b", sql_upper):
                return False, [], f"Security violation: Query contains forbidden database modification operation: '{keyword}'."
                
        if not (sql_upper.startswith("SELECT") or sql_upper.startswith("WITH")):
            return False, [], "Security violation: Query must start with SELECT or WITH."

        conn = get_connection()
        cur = conn.cursor()
        
        # Enforce transaction read-only state
        cur.execute("SET TRANSACTION READ ONLY;")
        cur.execute(sql_query)
        
        # Check if query returned rows (has a valid description)
        if cur.description:
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            results = [dict(zip(columns, row)) for row in rows]
        else:
            results = []
            
        # Commit txn (standard cleanup)
        conn.commit()
        return True, results, ""
    except Exception as e:
        error_msg = str(e)
        return False, [], error_msg
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()