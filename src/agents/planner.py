from pydantic import BaseModel, Field
from typing import Literal
from src.core.config import get_llm
from src.core.state import AgentState

class RouteDecision(BaseModel):
    route: Literal["sql", "rag", "both"] = Field(
        description="Soru sadece sayısal/sipariş/tedarikçi verisi gerektiriyorsa 'sql', sadece şirket politika/ceza kurallarını soruyorsa 'rag', hem veriyi hem de bu veriye uygulanacak politika/cezayı soruyorsa 'both' seçin."
    )

def planner_node(state: AgentState) -> dict:
    llm = get_llm()
    structured_llm = llm.with_structured_output(RouteDecision)
    
    prompt = f"""Sen kurumsal bir veri ve operasyon yönlendiricisisin. 
    Kullanıcının sorusunu analiz et ve hangi kaynaklara başvurulması gerektiğine karar ver.
    
    Kullanıcı Sorusu: {state['question']}
    """
    decision = structured_llm.invoke(prompt)
    print(f"[PLANNER] Seçilen Rota: {decision.route.upper()}")
    return {"route": decision.route, "sql_retry_count": 0}
# Soru yönlendirme ve planlama ajanı
