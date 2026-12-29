from src.core.state import AgentState
from src.tools.rag_tool import search_company_policies

def rag_agent_node(state: AgentState) -> dict:
    print("[RAG AGENT] Şirket politikaları taranıyor...")
    context = search_company_policies.invoke({"query": state["question"]})
    return {"rag_context": context}
# Doküman ve politika arama ajanı
