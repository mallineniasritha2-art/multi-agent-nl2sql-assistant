# Multi-Agent Natural Language to SQL Analytics Platform

A production-ready, enterprise-grade multi-agent AI system that translates Natural Language queries into optimized PostgreSQL SQL queries, validates them for security and schema conformance, executes them, and compiles detailed English explanations.

This platform is suitable for software engineering portfolios, illustrating complex LangGraph coordination, state management, and real-time visualization of agent workflows.

---

## 🏗️ System Architecture & Workflow

The platform orchestrates six specialized AI agents within a structured State Graph defined in LangGraph. If any execution or validation error is encountered, a feedback loop is triggered to auto-correct the query up to 3 times.

```mermaid
graph TD
    Start([User Query]) --> Planner[Planner Agent]
    Planner --> SchemaSelector[Schema Selector Agent]
    SchemaSelector --> SQLWriter[SQL Writer Agent]
    SQLWriter --> Validator[Validator Agent]
    
    Validator -->|Has Errors & Retry < 3| SQLWriter
    Validator -->|Safe & Schema Valid| Executor[Executor Agent]
    
    Executor -->|Database Error & Retry < 3| SQLWriter
    Executor -->|Execution Success| Explainer[Explainer Agent]
    
    Validator -->|Max Retries Reached| Explainer
    Executor -->|Max Retries Reached| Explainer
    
    Explainer --> End([Response & Results])
```

### Specialized Agents Defined
1. **Planner Agent**: Performs intent analysis on the user's natural language input, designing a step-by-step data extraction plan.
2. **Schema Selector Agent**: Truncates the database schema context so only tables matching the execution plan are sent to the writer, optimizing the LLM context size.
3. **SQL Writer Agent**: Writes syntactically correct PostgreSQL dialect queries. It accepts error feedback to rewrite queries if validator or executor checks fail.
4. **Validator Agent**: Semantically verifies table and column matching. It also enforces rigorous security filtering.
5. **Executor Agent**: Opens connection scopes, sets session states to read-only, runs queries, and extracts rows.
6. **Explainer Agent**: Interprets the raw PostgreSQL row outcomes back into clear business answers.

---

## 🛠️ Tech Stack

- **Core Framework**: Python 3.10+
- **AI Agent Orchestration**: LangGraph, LangChain
- **Language Model**: Groq Llama 3.3 70B (`llama-3.3-70b-versatile`)
- **Backend API**: FastAPI (with EventSource Streaming Support)
- **Web Frontend**: Streamlit (featuring Custom CSS/HTML, SSE clients, and SVG charts)
- **Database**: PostgreSQL (relational structure seeded with Faker mock data)
- **Testing**: PyTest

---

## ⚙️ Installation & Setup

### 1. Prerequisites
Ensure you have the following installed:
- Python 3.10 or newer
- PostgreSQL database server running locally (default port `5432`)

### 2. Environment Configurations
Clone this repository and create a `.env` file in the root directory:
```env
GROQ_API_KEY=gsk_...
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce_ai
DB_USER=postgres
DB_PASSWORD=your_postgres_password
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Database Setup & Mock Data Seeding
Run the automated schema setup and database builder:
```bash
python scripts/setup_db.py
```
This script will automatically:
1. Connect to PostgreSQL and create the database `ecommerce_ai` (if it does not exist).
2. Create 8 fully-indexed relational tables: `Categories`, `Products`, `Customers`, `Orders`, `OrderItems`, `Payments`, `Shipping`, and `Reviews`.
3. Populate the tables with realistic e-commerce data using the Python `Faker` library.

---

## 🚀 Running the Application

To run the complete platform, start both the backend API and frontend servers:

### 1. Start the FastAPI Backend
Launch the API server using Uvicorn on port **8001**:
```bash
uvicorn app.api.main:app --port 8001 --reload
```
- API Endpoint: `http://127.0.0.1:8001`
- Swagger UI Documentation: `http://127.0.0.1:8001/docs`

### 2. Start the Streamlit Frontend Dashboard
Launch the dashboard in a separate terminal:
```bash
streamlit run frontend/app.py
```
- Dashboard URL: `http://localhost:8501`

---

## 📈 System Benchmark Suite

The frontend includes a built-in **Agent Benchmarking Suite** tab that allows running predefined evaluation questions of varying complexities (Simple, Medium, Complex). It calculates and displays:
- **System Accuracy / Success Rate**: The percentage of queries that run successfully without syntax, schema, or validation warnings.
- **Average Response Latency**: The average duration for the entire multi-agent loop.
- **Query breakdowns**: Tabulates the generated SQL query and processing times for verification.

---

## 🛡️ Security & Read-Only Safety Enforcements

To secure database operations, two distinct layers of defense are implemented:
1. **Validator Level**: Rejects queries containing modification commands (`DROP`, `DELETE`, `UPDATE`, `ALTER`, `TRUNCATE`, `INSERT`) using strict regular expressions and LLM semantic validation. It also asserts that all statements must begin with `SELECT` or `WITH`.
2. **Database Session Level**: Before executing any query, the Executor issues `SET TRANSACTION READ ONLY;` to guarantee PostgreSQL throws a runtime violation on any write attempt.

---

## 🖼️ Screenshots Section

Here is a quick visual walkthrough of the dashboard interfaces:

### 1. Workspace Analytics Dashboard
*The workspace tab showing user query input, execution metrics, live status, and tabular results.*

### 2. Swarm Trace & Reasoning Panels
*Expandable panels showing the step-by-step logs and output files generated by each agent in the loop.*

### 3. Benchmark golden test suite
*Predefined system benchmarking showing success metrics, average latencies, and detailed results tables.*

---

## 🔮 Future Improvements

1. **Caching Layer**: Cache frequently asked natural language queries and their generated SQL counterparts using Redis to reduce LLM token consumption.
2. **Schema Selector Fine-Tuning**: Extend the schema selector to support database structures with hundreds of tables by introducing vector search (RAG) over table metadata.
3. **Advanced Schema Relations**: Add support for compound primary keys and multiple join path selections.
4. **Interactive SQL Editor**: Provide human-in-the-loop editing for advanced queries that fail validator checks.
