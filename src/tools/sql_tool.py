import sqlite3
from langchain_core.tools import tool

DB_PATH = "data/enterprise.db"

@tool
def get_database_schema() -> str:
    """Veritabanındaki tabloların isimlerini ve sütun yapılarını döndürür."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table';")
    schemas = [row[0] for row in cursor.fetchall() if row[0]]
    conn.close()
    return "\n\n".join(schemas)

@tool
def execute_sql_query(query: str) -> str:
    """
    Verilen SQL SELECT sorgusunu çalıştırır ve sonuçları döndürür.
    Güvenlik gereği yalnızca SELECT sorgularına izin verir.
    """
    cleaned_query = query.strip().upper()
    if not cleaned_query.startswith("SELECT"):
        return "HATA: Güvenlik politikası gereği yalnızca SELECT sorguları çalıştırılabilir."

    forbidden = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE"]
    if any(word in cleaned_query.split() for word in forbidden):
        return "HATA: Veri değiştirme veya silme komutları yasaktır."

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(query)
        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "Sorgu çalıştı ancak eşleşen kayıt bulunamadı."

        result = [f"Sütunlar: {', '.join(columns)}"]
        for row in rows:
            result.append(str(row))
        return "\n".join(result)

    except sqlite3.Error as e:
        return f"SQL_EXECUTION_ERROR: {str(e)}"
# Read-only güvenli veritabanı araçları
