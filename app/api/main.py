from fastapi import FastAPI, HTTPException
from app.workflow.graph import app_graph

app = FastAPI(
    title="Multi-Agent SQL API",
    version="1.0"
)

@app.get("/")
def home():
    return {
        "message": "Multi-Agent SQL API Running 🚀"
    }

@app.get("/execute")
def execute(query: str):
    """
    Triggers the Multi-Agent LangGraph workflow for the given natural language query.
    """
    if not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
        
    try:
        import time
        start_time = time.time()
        # Initialize LangGraph state
        initial_state = {
            "question": query,
            "plan": "",
            "selected_schema": {},
            "generated_sql": "",
            "results": [],
            "error_feedback": "",
            "retry_count": 0,
            "summary": "",
            "logs": [],
            "llm_time": 0.0,
            "sql_time": 0.0,
            "agent_outputs": {}
        }
        
        # Execute the workflow
        final_state = app_graph.invoke(initial_state)
        total_time = time.time() - start_time
        
        # Extract variables from final state
        plan = final_state.get("plan", "")
        sql = final_state.get("generated_sql", "")
        results = final_state.get("results", []) or []
        summary = final_state.get("summary", "")
        logs = final_state.get("logs", [])
        llm_time = final_state.get("llm_time", 0.0)
        sql_time = final_state.get("sql_time", 0.0)
        agent_outputs = final_state.get("agent_outputs", {})
        retry_count = final_state.get("retry_count", 0)
        
        return {
            "question": query,
            "plan": plan,
            "sql": sql,
            "summary": summary,
            "total_rows": len(results),
            "displayed_rows": min(len(results), 100),
            "rows": results[:100],
            "logs": logs,
            "metrics": {
                "total_time": total_time,
                "llm_time": llm_time,
                "sql_time": sql_time,
                "retry_count": retry_count
            },
            "agent_outputs": agent_outputs
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Workflow execution failed: {str(e)}")

@app.get("/execute_stream")
def execute_stream(query: str):
    """
    Streams the LangGraph workflow execution block-by-block.
    """
    from fastapi.responses import StreamingResponse
    import json
    
    if not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
        
    def stream_generator():
        import time
        start_time = time.time()
        initial_state = {
            "question": query,
            "plan": "",
            "selected_schema": {},
            "generated_sql": "",
            "results": [],
            "error_feedback": "",
            "retry_count": 0,
            "summary": "",
            "logs": [],
            "llm_time": 0.0,
            "sql_time": 0.0,
            "agent_outputs": {}
        }
        try:
            from fastapi.encoders import jsonable_encoder
            for event in app_graph.stream(initial_state):
                yield f"data: {json.dumps(jsonable_encoder(event))}\n\n"
                
            total_elapsed = time.time() - start_time
            yield f"data: {json.dumps({'status': 'complete', 'total_pipeline_time': total_elapsed})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'status': 'error', 'error': str(e)})}\n\n"
            
    return StreamingResponse(stream_generator(), media_type="text/event-stream")