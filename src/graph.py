from langgraph.graph import StateGraph, END
from src.core.config import get_llm, extract_text
from src.core.state import AgentState
from src.agents.planner import planner_node
from src.agents.sql_agent import sql_agent_node
from src.agents.rag_agent import rag_agent_node

def synthesizer_node(state: AgentState) -> dict:
    """Toplanan SQL verilerini ve RAG politikalarını birleştirip yönetici özeti üretir."""
    print("[SYNTHESIZER] Nihai rapor hazırlanıyor...")
    llm = get_llm()
    
    prompt = f"""Sen kıdemli bir Kurumsal Veri ve Operasyon Analistisin. 
    Aşağıdaki veritabanı sonuçlarını ve şirket politikalarını kullanarak kullanıcının sorusuna net, kuruşu kuruşuna doğru hesaplanmış ve profesyonel bir yanıt ver.
    
    Kullanıcı Sorusu: {state['question']}
    
    --- Veritabanı (SQL) Bulguları ---
    Sorgu: {state.get('sql_query', 'Çalıştırılmadı')}
    Sonuç: {state.get('sql_result', 'Veri yok')}
    
    --- Şirket Politikaları (RAG) ---
    {state.get('rag_context', 'Politika araması yapılmadı')}
    """
    response = llm.invoke(prompt)
    return {"final_answer": extract_text(response.content)}

def route_after_planner(state: AgentState) -> str:
    route = state.get("route")
    # 'rag' veya 'both' durumunda önce politika kurallarını öğren
    if route in ["rag", "both"]:
        return "rag_agent"
    return "sql_agent"

def route_after_rag(state: AgentState) -> str:
    if state.get("route") == "both":
        return "sql_agent"
    return "synthesizer"

def route_after_sql(state: AgentState) -> str:
    result = state.get("sql_result", "")
    retries = state.get("sql_retry_count", 0)
    
    if "SQL_EXECUTION_ERROR" in result and retries < 3:
        return "sql_agent"
    return "synthesizer"

def build_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("sql_agent", sql_agent_node)
    workflow.add_node("rag_agent", rag_agent_node)
    workflow.add_node("synthesizer", synthesizer_node)

    workflow.set_entry_point("planner")

    workflow.add_conditional_edges(
        "planner",
        route_after_planner,
        {
            "sql_agent": "sql_agent",
            "rag_agent": "rag_agent"
        }
    )

    workflow.add_conditional_edges(
        "rag_agent",
        route_after_rag,
        {
            "sql_agent": "sql_agent",
            "synthesizer": "synthesizer"
        }
    )

    workflow.add_conditional_edges(
        "sql_agent",
        route_after_sql,
        {
            "sql_agent": "sql_agent",
            "synthesizer": "synthesizer"
        }
    )

    workflow.add_edge("synthesizer", END)

    return workflow.compile()

if __name__ == "__main__":
    app = build_graph()
    test_question = "Geciken siparişlerin tedarikçi isimlerini, gecikme günlerini ve şirket politikamıza göre uygulanması gereken toplam ceza tutarlarını hesapla."
    
    print(f"\nSORU: {test_question}\n" + "-"*50)
    output = app.invoke({"question": test_question})
    print("-"*50 + f"\nNİHAİ YANIT:\n\n{output['final_answer']}")
