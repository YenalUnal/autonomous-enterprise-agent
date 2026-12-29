# LangGraph State tanımlamaları
from typing import TypedDict, Optional, Literal

class AgentState(TypedDict):
    question: str                                      # Kullanıcının orijinal sorusu
    route: Optional[Literal["sql", "rag", "both"]]     # Planner'ın seçtiği yol
    sql_query: Optional[str]                           # Üretilen SQL sorgusu
    sql_result: Optional[str]                          # SQL sorgusunun çıktısı veya hatası
    sql_retry_count: int                               # Hata düzeltme deneme sayacı
    rag_context: Optional[str]                         # Politika dokümanlarından gelen bilgi
    final_answer: Optional[str]                        # Kullanıcıya sunulacak nihai rapor
