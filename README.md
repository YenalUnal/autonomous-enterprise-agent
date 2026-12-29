# Autonomous Enterprise Data & Ops Agent

![CI Pipeline](https://github.com)
![Python 3.11+](https://shields.io)
![LangGraph](https://shields.io)
![FastAPI](https://shields.io)

An enterprise-grade, multi-agent AI system built with **LangGraph** and **Google Gemini** that autonomously routes, queries, and cross-references structured SQL databases with unstructured corporate policy documents (RAG), featuring a built-in **self-correction loop** for SQL execution errors.

## Architectural Overview

Unlike linear LLM chains, this system utilizes a stateful, cyclic graph architecture to handle complex operational queries requiring both quantitative data and qualitative business rules:

```mermaid
graph TD
    User([User Query]) --> Planner[Planner / Semantic Router]
    Planner -->|Policy Only| RAG[RAG Policy Agent]
    Planner -->|Hybrid: Data + Policy| RAG
    Planner -->|Data Only| SQL[SQL Generator Agent]
    RAG -->|Context Loaded| SQL
    RAG -->|Policy Answered| Synthesizer[Executive Synthesizer]
    SQL -->|Syntax/Schema Error| SelfCorrect{Retry < 3?}
    SelfCorrect -->|Yes: Feed Error Trace| SQL
    SelfCorrect -->|No| Synthesizer
    SQL -->|Valid Result| Synthesizer
    Synthesizer --> Output([Final Executive Report])
```

### Key Engineering Highlights
* **RAG-First Hybrid Routing:** For queries involving business logic (e.g., SLA penalty calculations), the router dynamically fetches policy constraints *before* generating SQL queries, preventing schema or logic hallucinations.
* **Autonomous Self-Correction Loop:** Captures `sqlite3.Error` traces at runtime and feeds them back into the SQL Agent state to self-heal malformed queries (up to 3 retries).
* **Deterministic Security Guardrails:** Enforces strict read-only (`SELECT`) validation at the tool execution layer, blocking destructive DDL/DML operations (`DROP`, `DELETE`, `UPDATE`, `INSERT`).
* **Production-Ready Serving & CI/CD:** Exposed via asynchronous **FastAPI** endpoints with Pydantic schema validation, containerized with **Docker**, and verified via automated **Pytest** security suites on **GitHub Actions**.

## Tech Stack
* **Orchestration:** LangGraph, LangChain Core
* **LLM & Embeddings:** Google Gemini (`gemini-3.5-flash-lite` & `gemini-embedding-001`)
* **Storage & Retrieval:** SQLite (Relational ERP Mock), ChromaDB (Vector Store)
* **Backend & DevOps:** FastAPI, Uvicorn, Docker, Pytest, GitHub Actions

## Quick Start

### 1. Clone & Setup Environment
```bash
git clone https://github.com
cd autonomous-enterprise-agent

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API Key & Seed Databases
```bash
cp .env.example .env
# Add your GOOGLE_API_KEY inside .env

python scripts/seed_db.py
```

### 3. Run API Server
```bash
uvicorn src.api:app --reload
```
Navigate to `http://localhost:8000/docs` to test the interactive Swagger UI.

## Example API Request & Output

**POST `/ask`**
```json
{
  "question": "Geciken siparişlerin tedarikçi isimlerini, gecikme günlerini ve şirket politikamıza göre uygulanması gereken toplam ceza tutarlarını hesapla."
}
```
* **Router Decision:** `both` (Cross-references `orders`/`suppliers` tables with `SLA_Politikasi_2026.pdf`)
* **Outcome:** Automatically identifies delayed orders, maps delay durations against tiered SLA penalty brackets (0-3 days tolerance, 4-7 days 5% penalty, >7 days 12% penalty + Risk Flag), and computes exact financial deductions.
