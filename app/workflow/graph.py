from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END

from app.agents.planner import planner
from app.agents.schema_selector import select_schema
from app.agents.sql_writer import sql_writer
from app.agents.validator import validate_sql
from app.agents.executor import execute_sql
from app.agents.explainer import explain

class SQLAgentState(TypedDict):
    question: str
    plan: str
    selected_schema: Dict[str, str]
    generated_sql: str
    results: List[Dict[str, Any]]
    error_feedback: str
    retry_count: int
    summary: str
    logs: List[str]
    llm_time: float
    sql_time: float
    agent_outputs: Dict[str, Any]

# Define Node functions
def planner_node(state: SQLAgentState) -> Dict[str, Any]:
    import time
    t0 = time.time()
    question = state["question"]
    plan_desc = planner(question)
    elapsed = time.time() - t0
    
    current_logs = state.get("logs", []) or []
    agent_outputs = state.get("agent_outputs", {}) or {}
    new_outputs = dict(agent_outputs)
    new_outputs["planner"] = {
        "plan": plan_desc,
        "elapsed": elapsed
    }
    
    return {
        "plan": plan_desc,
        "llm_time": state.get("llm_time", 0.0) + elapsed,
        "agent_outputs": new_outputs,
        "logs": current_logs + ["Planner Agent: Created a step-by-step query execution plan."]
    }

def schema_selector_node(state: SQLAgentState) -> Dict[str, Any]:
    import time
    t0 = time.time()
    question = state["question"]
    plan_desc = state["plan"]
    selected = select_schema(question, plan_desc)
    elapsed = time.time() - t0
    
    tables = ", ".join(selected.keys())
    current_logs = state.get("logs", []) or []
    
    agent_outputs = state.get("agent_outputs", {}) or {}
    new_outputs = dict(agent_outputs)
    new_outputs["schema_selector"] = {
        "selected_tables": list(selected.keys()),
        "selected_schema": selected,
        "elapsed": elapsed
    }
    
    return {
        "selected_schema": selected,
        "llm_time": state.get("llm_time", 0.0) + elapsed,
        "agent_outputs": new_outputs,
        "logs": current_logs + [f"Schema Selector Agent: Identified relevant tables: {tables}"]
    }

def sql_writer_node(state: SQLAgentState) -> Dict[str, Any]:
    import time
    t0 = time.time()
    question = state["question"]
    plan_desc = state["plan"]
    schema = state["selected_schema"]
    error = state.get("error_feedback", "")
    prev_sql = state.get("generated_sql", "")
    current_retry = state.get("retry_count", 0)
    current_logs = state.get("logs", []) or []
    
    # Generate the query
    sql = sql_writer(question, plan_desc, schema, error, prev_sql)
    elapsed = time.time() - t0
    
    # If we are repeating because of an error, increment the retry count
    new_retry_count = current_retry + 1 if error else current_retry
    
    log_msg = "SQL Writer Agent: Generated initial SQL query."
    if error:
        log_msg = f"SQL Writer Agent: Regenerated SQL query to fix previous error (Retry {new_retry_count}/3)."
        
    agent_outputs = state.get("agent_outputs", {}) or {}
    new_outputs = dict(agent_outputs)
    if "sql_writer" not in new_outputs:
        new_outputs["sql_writer"] = []
    new_outputs["sql_writer"].append({
        "sql": sql,
        "retry_attempt": new_retry_count,
        "elapsed": elapsed,
        "error_feedback": error
    })
        
    return {
        "generated_sql": sql,
        "retry_count": new_retry_count,
        "llm_time": state.get("llm_time", 0.0) + elapsed,
        "agent_outputs": new_outputs,
        "logs": current_logs + [log_msg]
    }

def validator_node(state: SQLAgentState) -> Dict[str, Any]:
    import time
    t0 = time.time()
    sql = state["generated_sql"]
    schema = state["selected_schema"]
    current_logs = state.get("logs", []) or []
    
    is_valid, feedback = validate_sql(sql, schema)
    elapsed = time.time() - t0
    
    agent_outputs = state.get("agent_outputs", {}) or {}
    new_outputs = dict(agent_outputs)
    if "validator" not in new_outputs:
        new_outputs["validator"] = []
    new_outputs["validator"].append({
        "is_valid": is_valid,
        "feedback": feedback,
        "elapsed": elapsed
    })
    
    if is_valid:
        return {
            "error_feedback": "",
            "llm_time": state.get("llm_time", 0.0) + elapsed,
            "agent_outputs": new_outputs,
            "logs": current_logs + ["Validator Agent: SQL query validated successfully (safe and matches schema)."]
        }
    else:
        return {
            "error_feedback": feedback,
            "llm_time": state.get("llm_time", 0.0) + elapsed,
            "agent_outputs": new_outputs,
            "logs": current_logs + [f"Validator Agent: Validation failed - {feedback}"]
        }

def executor_node(state: SQLAgentState) -> Dict[str, Any]:
    import time
    t0 = time.time()
    sql = state["generated_sql"]
    current_logs = state.get("logs", []) or []
    
    success, rows, error_msg = execute_sql(sql)
    elapsed = time.time() - t0
    
    agent_outputs = state.get("agent_outputs", {}) or {}
    new_outputs = dict(agent_outputs)
    if "executor" not in new_outputs:
        new_outputs["executor"] = []
    new_outputs["executor"].append({
        "success": success,
        "rows_count": len(rows) if success else 0,
        "error": error_msg,
        "elapsed": elapsed
    })
    
    if success:
        return {
            "results": rows,
            "error_feedback": "",
            "sql_time": state.get("sql_time", 0.0) + elapsed,
            "agent_outputs": new_outputs,
            "logs": current_logs + [f"Executor Agent: Executed SQL query. Returned {len(rows)} rows."]
        }
    else:
        return {
            "error_feedback": error_msg,
            "sql_time": state.get("sql_time", 0.0) + elapsed,
            "agent_outputs": new_outputs,
            "logs": current_logs + [f"Executor Agent: Database execution failed - {error_msg}"]
        }

def explainer_node(state: SQLAgentState) -> Dict[str, Any]:
    import time
    t0 = time.time()
    question = state["question"]
    sql = state.get("generated_sql", "")
    results = state.get("results", []) or []
    error = state.get("error_feedback", "")
    current_logs = state.get("logs", []) or []
    
    if error:
        summary = f"Sorry, I was unable to retrieve that data because of persistent errors. Detail: {error}"
        elapsed = 0.0
    else:
        summary = explain(question, sql, results)
        elapsed = time.time() - t0
        
    agent_outputs = state.get("agent_outputs", {}) or {}
    new_outputs = dict(agent_outputs)
    new_outputs["explainer"] = {
        "summary": summary,
        "elapsed": elapsed
    }
    
    return {
        "summary": summary,
        "llm_time": state.get("llm_time", 0.0) + elapsed,
        "agent_outputs": new_outputs,
        "logs": current_logs + ["Explainer Agent: Formulated response summary."]
    }


# Routing logic
MAX_RETRIES = 3

def route_after_validator(state: SQLAgentState) -> str:
    error = state.get("error_feedback", "")
    if error:
        if state.get("retry_count", 0) < MAX_RETRIES:
            return "sql_writer"
        else:
            return "explainer"
    return "executor"

def route_after_executor(state: SQLAgentState) -> str:
    error = state.get("error_feedback", "")
    if error:
        if state.get("retry_count", 0) < MAX_RETRIES:
            return "sql_writer"
        else:
            return "explainer"
    return "explainer"

# Build Graph
workflow = StateGraph(SQLAgentState)

# Add Nodes
workflow.add_node("planner", planner_node)
workflow.add_node("schema_selector", schema_selector_node)
workflow.add_node("sql_writer", sql_writer_node)
workflow.add_node("validator", validator_node)
workflow.add_node("executor", executor_node)
workflow.add_node("explainer", explainer_node)

# Set Entry Point
workflow.set_entry_point("planner")

# Set Links
workflow.add_edge("planner", "schema_selector")
workflow.add_edge("schema_selector", "sql_writer")
workflow.add_edge("sql_writer", "validator")

# Conditional edges
workflow.add_conditional_edges(
    "validator",
    route_after_validator,
    {
        "sql_writer": "sql_writer",
        "executor": "executor",
        "explainer": "explainer"
    }
)

workflow.add_conditional_edges(
    "executor",
    route_after_executor,
    {
        "sql_writer": "sql_writer",
        "explainer": "explainer"
    }
)

workflow.add_edge("explainer", END)

# Compile the Graph
app_graph = workflow.compile()
