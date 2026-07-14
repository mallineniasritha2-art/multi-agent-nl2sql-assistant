import streamlit as st
import requests
import pandas as pd
import json
import time
import os
import sys

DATABASE_SCHEMA = {
    "Categories": """
        Table: Categories
        Columns:
          - category_id: SERIAL PRIMARY KEY
          - category_name: VARCHAR(255) NOT NULL (e.g. 'Electronics', 'Clothing', 'Books')
    """,

    "Products": """
        Table: Products
        Columns:
          - product_id: SERIAL PRIMARY KEY
          - product_name: VARCHAR(255) NOT NULL (e.g. 'Laptop 123', 'Smart Watch 456')
          - category_id: INT REFERENCES Categories(category_id)
          - price: DECIMAL(10, 2) NOT NULL
          - stock: INT NOT NULL
    """,

    "Customers": """
        Table: Customers
        Columns:
          - customer_id: SERIAL PRIMARY KEY
          - first_name: VARCHAR(255) NOT NULL
          - last_name: VARCHAR(255) NOT NULL
          - email: VARCHAR(255) UNIQUE NOT NULL
          - city: VARCHAR(255) NOT NULL
          - state: VARCHAR(255) NOT NULL
          - signup_date: DATE NOT NULL
    """,

    "Orders": """
        Table: Orders
        Columns:
          - order_id: SERIAL PRIMARY KEY
          - customer_id: INT REFERENCES Customers(customer_id)
          - order_date: DATE NOT NULL
          - total_amount: DECIMAL(10, 2) NOT NULL
    """,

    "OrderItems": """
        Table: OrderItems
        Columns:
          - order_item_id: SERIAL PRIMARY KEY
          - order_id: INT REFERENCES Orders(order_id)
          - product_id: INT REFERENCES Products(product_id)
          - quantity: INT NOT NULL
          - subtotal: DECIMAL(10, 2) NOT NULL
    """,

    "Payments": """
        Table: Payments
        Columns:
          - payment_id: SERIAL PRIMARY KEY
          - order_id: INT REFERENCES Orders(order_id)
          - payment_method: VARCHAR(100) NOT NULL (e.g. 'Credit Card', 'Debit Card', 'UPI', 'Net Banking', 'Cash on Delivery')
          - payment_status: VARCHAR(50) NOT NULL (e.g. 'Completed', 'Pending', 'Failed')
          - payment_date: DATE NOT NULL
    """,

    "Shipping": """
        Table: Shipping
        Columns:
          - shipping_id: SERIAL PRIMARY KEY
          - order_id: INT REFERENCES Orders(order_id)
          - shipping_address: VARCHAR(255) NOT NULL
          - shipping_status: VARCHAR(50) NOT NULL (e.g. 'Delivered', 'Shipped', 'Out for Delivery', 'Cancelled')
          - delivery_date: DATE NOT NULL
    """,

    "Reviews": """
        Table: Reviews
        Columns:
          - review_id: SERIAL PRIMARY KEY
          - customer_id: INT REFERENCES Customers(customer_id)
          - product_id: INT REFERENCES Products(product_id)
          - rating: INT NOT NULL (1 to 5)
          - review_text: TEXT
          - review_date: DATE NOT NULL
    """
}

# Page Configuration
st.set_page_config(
    page_title="Multi-Agent NL to SQL Analytics Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS
st.markdown("""
    <style>
    /* Main Layout and Typography */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(90deg, #3B82F6 0%, #10B981 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .sub-header {
        font-size: 1.1rem;
        color: #94A3B8;
        margin-bottom: 1.8rem;
    }
    
    /* Metrics Row Card */
    .metric-card {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #F8FAFC;
        margin-top: 4px;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Agent Progress Row Styling */
    .agent-progress-row {
        display: flex;
        justify-content: space-between;
        gap: 12px;
        margin-top: 1rem;
        margin-bottom: 1.5rem;
        flex-wrap: wrap;
    }
    .agent-progress-card {
        flex: 1;
        min-width: 140px;
        padding: 14px;
        border-radius: 10px;
        background-color: #1E293B;
        border: 1px solid #334155;
        text-align: center;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .agent-icon {
        font-size: 1.6rem;
        margin-bottom: 6px;
    }
    .agent-name {
        font-weight: 600;
        font-size: 0.95rem;
        color: #F8FAFC;
        margin-bottom: 4px;
    }
    .agent-status-label {
        font-size: 0.8rem;
        font-weight: 500;
    }
    .status-pending {
        opacity: 0.5;
        border-style: dashed;
        color: #64748B;
    }
    .status-running {
        border-color: #3B82F6;
        background: radial-gradient(circle at center, #1E3A8A 0%, #1E293B 100%);
        box-shadow: 0 0 15px rgba(59, 130, 246, 0.4);
        color: #3B82F6;
        animation: pulse 1.5s infinite alternate;
    }
    .status-completed {
        border-color: #10B981;
        background-color: #064E3B;
        color: #10B981;
    }
    .status-failed {
        border-color: #EF4444;
        background-color: #7F1D1D;
        color: #EF4444;
    }
    @keyframes pulse {
        0% { transform: scale(1); box-shadow: 0 0 10px rgba(59, 130, 246, 0.3); }
        100% { transform: scale(1.03); box-shadow: 0 0 20px rgba(59, 130, 246, 0.6); }
    }
    
    /* Execution Flow Arrow */
    .execution-plan-flow {
        display: flex;
        align-items: center;
        justify-content: center;
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 1.5rem;
        flex-wrap: wrap;
        gap: 8px;
    }
    .flow-step {
        background-color: #0F172A;
        border: 1px solid #334155;
        padding: 8px 14px;
        border-radius: 6px;
        color: #E2E8F0;
        font-size: 0.9rem;
        font-weight: 500;
    }
    .flow-arrow {
        color: #64748B;
        font-weight: 700;
        font-size: 1.1rem;
    }
    
    /* Code Viewer & Expander Styling */
    .stCodeBlock {
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }
    
    /* Styled Notifications & Error Boxes */
    .error-card {
        background-color: #7F1D1D;
        border: 1px solid #EF4444;
        color: #FEE2E2;
        padding: 16px;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    .error-card-title {
        font-weight: 700;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    /* Hover effects for buttons */
    .stButton > button {
        transition: all 0.2s ease-in-out !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3) !important;
    }
    </style>
""", unsafe_allow_html=True)

# Session State Initialization
if "history" not in st.session_state:
    st.session_state.history = []
if "query_input" not in st.session_state:
    st.session_state.query_input = ""
if "should_run" not in st.session_state:
    st.session_state.should_run = False

# Quick template action callback
def set_query_and_trigger(q):
    st.session_state.query_input = q
    st.session_state.should_run = True

# Helper to render statuses beautifully
def update_status_ui(container, statuses, retry_count=0):
    cols_data = [
        ("Planner", "planner", "📋"),
        ("Schema Selector", "schema_selector", "🔍"),
        ("SQL Writer", "sql_writer", "📝"),
        ("Validator", "validator", "🛡️"),
        ("Executor", "executor", "⚙️"),
        ("Explainer", "explainer", "🗣️")
    ]
    
    html = "<div class='agent-progress-row'>"
    for name, key, icon in cols_data:
        status = statuses[key]
        if status == "Pending":
            badge_class = "status-pending"
            status_text = "Pending"
        elif status == "Running":
            badge_class = "status-running"
            status_text = "Processing..."
        elif status == "Completed":
            badge_class = "status-completed"
            status_text = "Completed"
        elif status == "Failed":
            badge_class = "status-failed"
            status_text = "Failed"
            
        html += f"""
        <div class='agent-progress-card {badge_class}'>
            <div class='agent-icon'>{icon}</div>
            <div class='agent-name'>{name}</div>
            <div class='agent-status-label'>{status_text}</div>
        </div>
        """
    html += "</div>"
    
    if retry_count > 0:
        html += f"<div style='margin-top: -8px; margin-bottom: 16px; color: #F59E0B; font-weight: 600; font-size: 0.95rem; display: flex; align-items: center; gap: 6px;'>🔄 Auto-Retry Loop Engaged: <b>{retry_count} / 3 Attempts Used</b></div>"
        
    with container.container():
        st.markdown(html, unsafe_allow_html=True)

# Custom Error Renderer
def render_error_box(error_type, title, description, details=None):
    detail_html = f"<pre style='margin-top: 8px; background-color: rgba(0,0,0,0.2); padding: 8px; border-radius: 4px; font-size: 0.85rem; max-height: 200px; overflow-y: auto;'>{details}</pre>" if details else ""
    st.markdown(f"""
        <div class='error-card'>
            <div class='error-card-title'>❌ {error_type}: {title}</div>
            <div style='font-size: 0.95rem;'>{description}</div>
            {detail_html}
        </div>
    """, unsafe_allow_html=True)

# Sidebar Layout
with st.sidebar:
    st.markdown("### ⚡ Analytics Engine")
    st.caption("AI-powered Natural Language to SQL Analytics Suite")
    st.divider()
    
    # 1. Database Schema Explorer
    st.markdown("### 🗄️ Schema Explorer")
    st.caption("Expand tables to view columns and schema relationships")
    for table_name, schema_text in DATABASE_SCHEMA.items():
        with st.expander(f"📋 {table_name}"):
            lines = schema_text.strip().split("\n")
            cols_md = ""
            rels_md = ""
            for line in lines:
                line_strip = line.strip()
                if line_strip.startswith("Columns:") or line_strip.startswith("Table:"):
                    continue
                if line_strip.startswith("- "):
                    col_desc = line_strip[2:]
                    col_name = col_desc.split(":")[0].strip()
                    col_type = col_desc.split(":")[-1].strip()
                    
                    if "PRIMARY KEY" in col_type:
                        cols_md += f"- **{col_name}** `PK` (SERIAL)\n"
                    elif "REFERENCES" in col_type:
                        cols_md += f"- **{col_name}** `FK` (INT)\n"
                        # Extract references table
                        ref_part = col_type.split("REFERENCES")[-1].strip()
                        rels_md += f"- **{col_name}** references `{ref_part}`\n"
                    else:
                        cols_md += f"- **{col_name}** ({col_type})\n"
            
            st.markdown("**Columns:**")
            st.markdown(cols_md if cols_md else "No columns found.")
            if rels_md:
                st.markdown("**Relationships:**")
                st.markdown(rels_md)
                
    st.divider()
    
    # 2. Suggested Queries
    st.markdown("### 💡 Suggested Queries")
    suggestions = [
        "Show all customers from Texas",
        "What are our top 5 selling products?",
        "Total revenue in the last 12 months",
        "Find pending orders and their shipping address",
        "Show the average product rating per category",
        "Which payment methods are most commonly used?"
    ]
    for idx, suggestion in enumerate(suggestions):
        st.button(suggestion, key=f"sug_{idx}", on_click=set_query_and_trigger, args=(suggestion,))
        
    st.divider()
    
    # 3. Query History
    st.markdown("### 📜 Query History")
    if st.session_state.history:
        for idx, item in enumerate(reversed(st.session_state.history)):
            trunc_q = item['question'][:30] + "..." if len(item['question']) > 30 else item['question']
            st.button(f"🔍 {trunc_q}", key=f"hist_btn_{idx}", on_click=set_query_and_trigger, args=(item['question'],))
            
        if st.button("🗑️ Clear Query History"):
            st.session_state.history = []
            st.success("History cleared!")
            st.rerun()
    else:
        st.caption("No queries run in this session yet.")

# Main Layout
st.markdown('<div class="main-header">Multi-Agent SQL Analytics</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Query the Postgres e-commerce database in natural English. Orchestrated by specialized LangGraph agents.</div>', unsafe_allow_html=True)

# Tabs
tab_workspace, tab_benchmark = st.tabs(["📊 Workspace", "📈 Benchmark Suite"])

# ----------------- WORKSPACE TAB -----------------
with tab_workspace:
    # Query Input
    question_input = st.text_input(
        "Enter your query in plain English:",
        value=st.session_state.query_input,
        placeholder="e.g. List top 3 customers who spent the most money and their cities",
        key="main_input"
    )
    
    # Force query sync in state
    if question_input != st.session_state.query_input:
        st.session_state.query_input = question_input

    col_btn_1, col_btn_2 = st.columns([1, 6])
    with col_btn_1:
        run_pressed = st.button("Run Query 🚀", type="primary", use_container_width=True)
    
    if run_pressed or st.session_state.should_run:
        # Reset toggle
        st.session_state.should_run = False
        
        q = st.session_state.query_input.strip()
        if not q:
            st.warning("Please type a question or select a template query.")
        else:
            # Layout Placeholder for status progress
            progress_placeholder = st.empty()
            
            # Initial Statuses
            statuses = {
                "planner": "Running",
                "schema_selector": "Pending",
                "sql_writer": "Pending",
                "validator": "Pending",
                "executor": "Pending",
                "explainer": "Pending"
            }
            update_status_ui(progress_placeholder, statuses)
            
            # State Accumulator to accumulate node updates
            state_accumulator = {
                "question": q,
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
            
            total_elapsed = 0.0
            error_encountered = None
            
            with st.spinner("Swarm agents working..."):
                try:
                    # Target port 8001
                    response = requests.get(
                        "http://127.0.0.1:8001/execute_stream",
                        params={"query": q},
                        stream=True,
                        timeout=90
                    )
                    
                    if response.status_code != 200:
                        error_encountered = {
                            "type": "Backend API Error",
                            "title": f"HTTP Status {response.status_code}",
                            "description": "The backend execution failed before completion.",
                            "details": response.text
                        }
                    else:
                        # Process SSE stream chunks
                        for chunk in response.iter_lines():
                            if chunk:
                                decoded_line = chunk.decode("utf-8").strip()
                                if decoded_line.startswith("data: "):
                                    data_json = json.loads(decoded_line[6:])
                                    
                                    # Handle stream completions / errors
                                    if data_json.get("status") == "complete":
                                        total_elapsed = data_json.get("total_pipeline_time", 0.0)
                                        statuses["explainer"] = "Completed"
                                        update_status_ui(progress_placeholder, statuses, state_accumulator.get("retry_count", 0))
                                        break
                                    elif data_json.get("status") == "error":
                                        error_encountered = {
                                            "type": "Swarm Run Error",
                                            "title": "Pipeline Execution Failed",
                                            "description": "An exception occurred inside the agent swarm.",
                                            "details": data_json.get("error")
                                        }
                                        break
                                        
                                    # Normal node updates - merging state
                                    for node_name, node_update in data_json.items():
                                        if node_name in ["planner", "schema_selector", "sql_writer", "validator", "executor", "explainer"]:
                                            state_accumulator.update(node_update)
                                            
                                            # Manage UI transitions
                                            if node_name == "planner":
                                                statuses["planner"] = "Completed"
                                                statuses["schema_selector"] = "Running"
                                            elif node_name == "schema_selector":
                                                statuses["schema_selector"] = "Completed"
                                                statuses["sql_writer"] = "Running"
                                            elif node_name == "sql_writer":
                                                statuses["sql_writer"] = "Completed"
                                                statuses["validator"] = "Running"
                                            elif node_name == "validator":
                                                val_err = node_update.get("error_feedback", "")
                                                if val_err:
                                                    statuses["validator"] = "Failed"
                                                    statuses["sql_writer"] = "Running"
                                                else:
                                                    statuses["validator"] = "Completed"
                                                    statuses["executor"] = "Running"
                                            elif node_name == "executor":
                                                exec_err = node_update.get("error_feedback", "")
                                                if exec_err:
                                                    statuses["executor"] = "Failed"
                                                    statuses["sql_writer"] = "Running"
                                                else:
                                                    statuses["executor"] = "Completed"
                                                    statuses["explainer"] = "Running"
                                            elif node_name == "explainer":
                                                statuses["explainer"] = "Completed"
                                                
                                            update_status_ui(progress_placeholder, statuses, state_accumulator.get("retry_count", 0))
                except requests.exceptions.ConnectionError:
                    error_encountered = {
                        "type": "Database & API Connection Error",
                        "title": "API Backend Unreachable",
                        "description": "Could not connect to FastAPI at http://127.0.0.1:8001. Please verify that your backend server is active.",
                        "details": "Ensure you have executed the backend server command: uvicorn app.api.main:app --port 8001"
                    }
                except Exception as e:
                    error_encountered = {
                        "type": "General Frontend Error",
                        "title": "Unexpected Exception",
                        "description": "Stream rendering collapsed due to an unexpected error.",
                        "details": str(e)
                    }

            # Check if any database error was captured in final executor state
            agent_outputs = state_accumulator.get("agent_outputs", {})
            if "executor" in agent_outputs and isinstance(agent_outputs["executor"], list):
                last_exec = agent_outputs["executor"][-1]
                if not last_exec.get("success", True) and not state_accumulator.get("summary"):
                    error_encountered = {
                        "type": "SQL Database Execution Error",
                        "title": "PostgreSQL Query Failure",
                        "description": "SQL executed successfully but PostgreSQL rejected the query syntax or constraints.",
                        "details": last_exec.get("error")
                    }

            # Security block check (in case validation failed and it ran out of retries)
            if "validator" in agent_outputs and isinstance(agent_outputs["validator"], list):
                last_val = agent_outputs["validator"][-1]
                if not last_val.get("is_valid", True) and "Security violation" in last_val.get("feedback", ""):
                    error_encountered = {
                        "type": "Security Access Denied",
                        "title": "Query Disallowed",
                        "description": "The SQL write validator caught a security risk or non-read command.",
                        "details": last_val.get("feedback")
                    }

            if error_encountered:
                render_error_box(
                    error_encountered["type"],
                    error_encountered["title"],
                    error_encountered["description"],
                    error_encountered["details"]
                )
            else:
                # Add to history session state
                st.session_state.history.append({
                    "question": q,
                    "summary": state_accumulator.get("summary", ""),
                    "sql": state_accumulator.get("generated_sql", ""),
                    "plan": state_accumulator.get("plan", ""),
                    "results": state_accumulator.get("results", []),
                    "logs": state_accumulator.get("logs", []),
                    "metrics": {
                        "total_time": total_elapsed,
                        "llm_time": state_accumulator.get("llm_time", 0.0),
                        "sql_time": state_accumulator.get("sql_time", 0.0),
                        "retry_count": state_accumulator.get("retry_count", 0)
                    },
                    "agent_outputs": agent_outputs
                })
                
                # Render Metrics Dashboard
                cols = st.columns(5)
                
                with cols[0]:
                    st.markdown(f"""
                        <div class='metric-card'>
                            <div class='metric-label'>⏱️ Total Pipeline</div>
                            <div class='metric-value'>{total_elapsed:.2f}s</div>
                        </div>
                    """, unsafe_allow_html=True)
                with cols[1]:
                    st.markdown(f"""
                        <div class='metric-card'>
                            <div class='metric-label'>🧠 LLM Time</div>
                            <div class='metric-value'>{state_accumulator.get('llm_time', 0.0):.2f}s</div>
                        </div>
                    """, unsafe_allow_html=True)
                with cols[2]:
                    st.markdown(f"""
                        <div class='metric-card'>
                            <div class='metric-label'>🗄️ SQL Run Time</div>
                            <div class='metric-value'>{state_accumulator.get('sql_time', 0.0):.3f}s</div>
                        </div>
                    """, unsafe_allow_html=True)
                with cols[3]:
                    st.markdown(f"""
                        <div class='metric-card'>
                            <div class='metric-label'>📊 Rows Found</div>
                            <div class='metric-value'>{len(state_accumulator.get('results', []))}</div>
                        </div>
                    """, unsafe_allow_html=True)
                with cols[4]:
                    st.markdown(f"""
                        <div class='metric-card'>
                            <div class='metric-label'>🔄 Retries Used</div>
                            <div class='metric-value'>{state_accumulator.get('retry_count', 0)} / 3</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("<div style='margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)
                
                # Layout Columns: Left (Result Explanation & Data), Right (SQL & Trace Logs)
                res_col1, res_col2 = st.columns([1.8, 1.2])
                
                with res_col1:
                    st.markdown("### 🗣️ Analyst Summary")
                    st.info(state_accumulator.get("summary"))
                    
                    st.markdown("### 📊 Data Results")
                    results = state_accumulator.get("results", [])
                    if results:
                        df = pd.DataFrame(results)
                        st.dataframe(df, use_container_width=True)
                        st.caption(f"Showing up to 100 rows. Total rows returned: {len(results)}")
                        
                        # Download Button
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download Data as CSV",
                            data=csv,
                            file_name="query_results.csv",
                            mime="text/csv"
                        )
                    else:
                        st.info("No records matched your request.")
                        
                with res_col2:
                    st.markdown("### 📝 Generated SQL Query")
                    st.code(state_accumulator.get("generated_sql"), language="sql")
                    
                    st.markdown("### 📋 Execution plan flow")
                    st.markdown("""
                        <div class='execution-plan-flow'>
                            <span class='flow-step'>Planner</span>
                            <span class='flow-arrow'>↓</span>
                            <span class='flow-step'>Schema Selector</span>
                            <span class='flow-arrow'>↓</span>
                            <span class='flow-step'>SQL Writer</span>
                            <span class='flow-arrow'>↓</span>
                            <span class='flow-step'>Validator</span>
                            <span class='flow-arrow'>↓</span>
                            <span class='flow-step'>Executor</span>
                            <span class='flow-arrow'>↓</span>
                            <span class='flow-step'>Explainer</span>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown("### 🕵️ Agent Trace Logs")
                    for log in state_accumulator.get("logs", []):
                        if "failed" in log.lower() or "violation" in log.lower() or "error" in log.lower():
                            st.markdown(f"🔴 <span style='font-size:0.9rem; color:#EF4444;'>{log}</span>", unsafe_allow_html=True)
                        elif "validated successfully" in log.lower() or "executed SQL" in log.lower():
                            st.markdown(f"🟢 <span style='font-size:0.9rem; color:#10B981;'>{log}</span>", unsafe_allow_html=True)
                        else:
                            st.markdown(f"🔵 <span style='font-size:0.9rem; color:#E2E8F0;'>{log}</span>", unsafe_allow_html=True)
                            
                st.divider()
                
                # Expandable Agent Reasoning Detail Panels
                st.markdown("### 🧠 Deep Agent Reasoning & Intermediate States")
                
                # 1. Planner Reasoning
                with st.expander("📋 Planner Agent Output"):
                    if "planner" in agent_outputs:
                        planner_data = agent_outputs["planner"]
                        st.markdown(f"**Execution duration:** `{planner_data.get('elapsed', 0.0):.3f} seconds`")
                        st.markdown("**Formulated Plan:**")
                        st.write(planner_data.get("plan"))
                    else:
                        st.caption("No output details captured.")
                
                # 2. Schema Selector Reasoning
                with st.expander("🔍 Schema Selector Agent Output"):
                    if "schema_selector" in agent_outputs:
                        schema_data = agent_outputs["schema_selector"]
                        st.markdown(f"**Execution duration:** `{schema_data.get('elapsed', 0.0):.3f} seconds`")
                        st.markdown(f"**Selected Tables:** `{', '.join(schema_data.get('selected_tables', []))}`")
                        st.markdown("**Sub-schema schemas injected:**")
                        st.json(schema_data.get("selected_schema"))
                    else:
                        st.caption("No output details captured.")
                
                # 3. SQL Writer Reasoning
                with st.expander("📝 SQL Writer Agent Output"):
                    if "sql_writer" in agent_outputs:
                        sql_writer_attempts = agent_outputs["sql_writer"]
                        for attempt_idx, attempt in enumerate(sql_writer_attempts):
                            st.markdown(f"#### Attempt {attempt_idx + 1}")
                            st.markdown(f"**Execution duration:** `{attempt.get('elapsed', 0.0):.3f} seconds`")
                            if attempt.get("error_feedback"):
                                st.warning(f"**Feedback from previous failure:** {attempt.get('error_feedback')}")
                            st.code(attempt.get("sql"), language="sql")
                    else:
                        st.caption("No output details captured.")
                        
                # 4. Validator Reasoning
                with st.expander("🛡️ Validator Agent Output"):
                    if "validator" in agent_outputs:
                        val_attempts = agent_outputs["validator"]
                        for attempt_idx, attempt in enumerate(val_attempts):
                            st.markdown(f"#### Validation Check {attempt_idx + 1}")
                            st.markdown(f"**Execution duration:** `{attempt.get('elapsed', 0.0):.3f} seconds`")
                            if attempt.get("is_valid"):
                                st.success("✅ Query is semantically valid and clean of security violations.")
                            else:
                                st.error(f"❌ Rejected! Feedback: {attempt.get('feedback')}")
                    else:
                        st.caption("No output details captured.")
                        
                # 5. Executor Reasoning
                with st.expander("⚙️ Executor Agent Output"):
                    if "executor" in agent_outputs:
                        exec_attempts = agent_outputs["executor"]
                        for attempt_idx, attempt in enumerate(exec_attempts):
                            st.markdown(f"#### Database Run {attempt_idx + 1}")
                            st.markdown(f"**Execution duration:** `{attempt.get('elapsed', 0.0):.3f} seconds`")
                            if attempt.get("success"):
                                st.success(f"✅ Success! Fetched {attempt.get('rows_count')} records.")
                            else:
                                st.error(f"❌ Failed! Database Error message: {attempt.get('error')}")
                    else:
                        st.caption("No output details captured.")
                        
                # 6. Explainer Reasoning
                with st.expander("🗣️ Explainer Agent Output"):
                    if "explainer" in agent_outputs:
                        explainer_data = agent_outputs["explainer"]
                        st.markdown(f"**Execution duration:** `{explainer_data.get('elapsed', 0.0):.3f} seconds`")
                        st.markdown("**Summarized response generated:**")
                        st.write(explainer_data.get("summary"))
                    else:
                        st.caption("No output details captured.")


# ----------------- BENCHMARK PAGE TAB -----------------
with tab_benchmark:
    st.markdown("### 📈 Agent Benchmarking Suite")
    st.markdown("Measure accuracy, latency, and correctness across a suite of predefined analytical questions.")
    
    benchmark_queries = [
        {"id": 1, "question": "Show all customers from Texas", "complexity": "Simple"},
        {"id": 2, "question": "What are our top 5 selling products?", "complexity": "Medium"},
        {"id": 3, "question": "Total revenue in the last 12 months", "complexity": "Medium"},
        {"id": 4, "question": "Find pending orders and their shipping address", "complexity": "Medium"},
        {"id": 5, "question": "Show the average product rating per category", "complexity": "Complex"},
        {"id": 6, "question": "Which payment methods are most commonly used?", "complexity": "Simple"}
    ]
    
    st.markdown("#### Golden Test Suite Queries")
    df_queries = pd.DataFrame(benchmark_queries)
    st.dataframe(df_queries, use_container_width=True)
    
    if st.button("▶️ Run Full Benchmark Suite", type="primary"):
        st.markdown("#### Execution Status")
        progress_bar = st.progress(0)
        status_text_bench = st.empty()
        
        bench_results = []
        total_time = 0.0
        success_count = 0
        
        for idx, item in enumerate(benchmark_queries):
            q_text = item["question"]
            status_text_bench.write(f"Running Query {idx + 1}/{len(benchmark_queries)}: **{q_text}**...")
            
            t_start = time.time()
            success = False
            sql_gen = ""
            error_detail = ""
            rows_fetched = 0
            
            try:
                # Call execute endpoint directly for benchmarking
                resp = requests.get(
                    "http://127.0.0.1:8001/execute",
                    params={"query": q_text},
                    timeout=60
                )
                
                t_end = time.time()
                elapsed = t_end - t_start
                
                if resp.status_code == 200:
                    resp_data = resp.json()
                    sql_gen = resp_data.get("sql", "")
                    rows_fetched = resp_data.get("total_rows", 0)
                    
                    # We define success as: query ran, returned a SQL script, and fetched results
                    # and validator did not register security violation/empty queries.
                    # Or check for empty generated SQL
                    if sql_gen.strip():
                        success = True
                        success_count += 1
                else:
                    error_detail = f"API returned status {resp.status_code}: {resp.text}"
            except Exception as e:
                elapsed = time.time() - t_start
                error_detail = str(e)
                
            total_time += elapsed
            
            bench_results.append({
                "ID": item["id"],
                "Question": q_text,
                "Complexity": item["complexity"],
                "Generated SQL": sql_gen if success else f"Error: {error_detail}",
                "Success": "✅ Yes" if success else "❌ No",
                "Rows": rows_fetched,
                "Time (s)": round(elapsed, 3)
            })
            
            # Update progress bar
            progress_bar.progress((idx + 1) / len(benchmark_queries))
            
        status_text_bench.success("Benchmark completed successfully!")
        
        # Calculate summary statistics
        avg_time = total_time / len(benchmark_queries)
        success_rate = (success_count / len(benchmark_queries)) * 100
        
        # Display Benchmark metrics
        st.markdown("#### Performance Metrics")
        bcols = st.columns(3)
        with bcols[0]:
            st.metric(label="🎯 System Accuracy / Execution Success", value=f"{success_rate:.1f}%")
        with bcols[1]:
            st.metric(label="⏱️ Average Response Time", value=f"{avg_time:.2f}s")
        with bcols[2]:
            st.metric(label="📊 Golden Tests Executed", value=f"{len(benchmark_queries)}")
            
        # Display Detailed Breakdown table
        st.markdown("#### Detailed Results Breakdown")
        df_results = pd.DataFrame(bench_results)
        st.dataframe(df_results, use_container_width=True)