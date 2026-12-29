import os
import sqlite3
from src.tools.sql_tool import execute_sql_query, get_database_schema

def setup_module(module):
    """CI ortamında veritabanı yoksa test için geçici tablo oluşturur."""
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect("data/enterprise.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS test_items (id INTEGER, name TEXT)")
    cursor.execute("INSERT INTO test_items VALUES (1, 'Test')")
    conn.commit()
    conn.close()

def test_sql_tool_blocks_destructive_queries():
    """SQL aracının DROP veya DELETE komutlarını engellediğini doğrular."""
    res_drop = execute_sql_query.invoke({"query": "DROP TABLE test_items"})
    res_delete = execute_sql_query.invoke({"query": "DELETE FROM test_items"})
    assert "HATA" in res_drop
    assert "HATA" in res_delete

def test_sql_tool_allows_select_queries():
    """SQL aracının geçerli SELECT sorgularını çalıştırdığını doğrular."""
    res = execute_sql_query.invoke({"query": "SELECT * FROM test_items"})
    assert "Test" in res

def test_schema_retrieval():
    """Veritabanı şemasının okunabildiğini doğrular."""
    schema = get_database_schema.invoke({})
    assert "CREATE TABLE" in schema
# Ajan akışı ve araç testleri
