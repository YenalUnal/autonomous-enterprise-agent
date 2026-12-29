from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.graph import build_graph

app = FastAPI(
    title="Autonomous Enterprise Data & Ops Agent API",
    description="LangGraph tabanlı çok ajanlı kurumsal veri analisti",
    version="1.0.0"
)

agent_graph = build_graph()

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    route: str
    sql_query: str | None
    answer: str

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/ask", response_model=QueryResponse)
def ask_agent(request: QueryRequest):
    try:
        result = agent_graph.invoke({"question": request.question})
        return QueryResponse(
            route=result.get("route", "unknown"),
            sql_query=result.get("sql_query"),
            answer=result.get("final_answer", "Yanıt üretilemedi.")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
# FastAPI uygulama giriş noktası
