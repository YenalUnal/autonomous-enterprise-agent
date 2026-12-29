from src.core.config import get_llm, extract_text
from src.core.state import AgentState
from src.tools.sql_tool import get_database_schema, execute_sql_query

def sql_agent_node(state: AgentState) -> dict:
    llm = get_llm()
    schema = get_database_schema.invoke({})
    retry_count = state.get("sql_retry_count", 0)
    previous_error = state.get("sql_result", "")
    previous_query = state.get("sql_query", "")
    rag_context = state.get("rag_context", "Henüz politika bilgisi çekilmedi.")

    if previous_error and "SQL_EXECUTION_ERROR" in previous_error:
        print(f"[SQL AGENT] Hata tespit edildi, sorgu düzeltiliyor (Deneme {retry_count + 1})...")
        prompt = f"""Yazdığın önceki SQL sorgusu veritabanında hata verdi. Hatayı analiz et ve düzeltilmiş yeni bir SQLite SELECT sorgusu yaz.
        
        Veritabanı Şeması:
        {schema}
        
        Kullanıcı Sorusu: {state['question']}
        İlgili Şirket Politikaları: {rag_context}
        Hatalı Sorgu: {previous_query}
        Alınan Hata: {previous_error}
        
        Sadece geçerli SQL sorgusunu döndür, markdown (```sql) veya açıklama ekleme."""
    else:
        print("[SQL AGENT] SQL sorgusu üretiliyor...")
        prompt = f"""Aşağıdaki SQLite veritabanı şemasını ve şirket politikalarını dikkate alarak, kullanıcının sorusunu eksiksiz yanıtlamak için gereken tüm ham verileri (tutar, gün, neden vb.) getirecek bir SELECT sorgusu yaz.
        NOT: Hesaplamaları SQL içinde tahmin ederek yapma, gereken tüm sütunları tablodan çek.
        
        Veritabanı Şeması:
        {schema}
        
        İlgili Şirket Politikaları:
        {rag_context}
        
        Kullanıcı Sorusu: {state['question']}
        
        Sadece geçerli SQL sorgusunu döndür, markdown (```sql) veya açıklama ekleme."""

    response = llm.invoke(prompt)
    raw_text = extract_text(response.content)
    generated_sql = raw_text.strip().replace("```sql", "").replace("```", "").strip()
    print(f"[SQL AGENT] Çalıştırılan Sorgu: {generated_sql}")

    result = execute_sql_query.invoke({"query": generated_sql})
    
    return {
        "sql_query": generated_sql,
        "sql_result": result,
        "sql_retry_count": retry_count + 1
    }
