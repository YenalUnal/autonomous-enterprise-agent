import os
import sqlite3
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

load_dotenv()

DB_PATH = "data/enterprise.db"
CHROMA_PATH = "data/chroma_db"

def seed_sqlite():
    os.makedirs("data", exist_ok=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE suppliers (
        supplier_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        city TEXT NOT NULL,
        reliability_score REAL
    )
    """)

    cursor.execute("""
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        supplier_id INTEGER,
        product_category TEXT,
        order_amount REAL,
        status TEXT,
        delay_days INTEGER,
        delay_reason TEXT,
        order_date TEXT,
        FOREIGN KEY (supplier_id) REFERENCES suppliers (supplier_id)
    )
    """)

    suppliers = [
        (1, "Ege Lojistik ve Ambalaj A.Ş.", "İzmir", 0.92),
        (2, "Anadolu Hammadde Ltd.", "Manisa", 0.78),
        (3, "Körfez Endüstriyel Tedarik", "İzmir", 0.85),
        (4, "Marmara Komponent Sanayi", "Bursa", 0.65),
    ]
    cursor.executemany("INSERT INTO suppliers VALUES (?, ?, ?, ?)", suppliers)

    orders = [
        (101, 1, "Ambalaj", 45000.0, "Delivered", 0, None, "2026-11-05"),
        (102, 2, "Kimyasal Hammadde", 120000.0, "Delayed", 6, "Gümrük beklemesi", "2026-11-10"),
        (103, 4, "Elektronik Parça", 85000.0, "Delayed", 9, "Üretim hattı arızası", "2026-11-12"),
        (104, 3, "Metal Bağlantı", 32000.0, "Delivered", 1, "Hava muhalefeti", "2026-11-15"),
        (105, 4, "Elektronik Parça", 150000.0, "Delayed", 12, "Stok yetersizliği", "2026-11-20"),
        (106, 2, "Plastik Granül", 64000.0, "Delayed", 4, "Araç arızası", "2026-11-25"),
        (107, 1, "Ambalaj", 52000.0, "Delivered", 0, None, "2026-11-28"),
    ]
    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)", orders)

    conn.commit()
    conn.close()
    print(f"SQLite veritabanı oluşturuldu: {DB_PATH}")

def seed_vector_db():
    policies = [
        Document(
            page_content="Tedarikçi Teslimat Gecikme Politikası (Madde 4.1): 3 iş gününe kadar olan teslimat gecikmeleri tolerans kapsamındadır ve cezai işlem uygulanmaz.",
            metadata={"source": "SLA_Politikasi_2026.pdf", "section": "4.1"}
        ),
        Document(
            page_content="Tedarikçi Teslimat Gecikme Politikası (Madde 4.2): 4 ile 7 gün arasındaki gecikmelerde, ilgili sipariş tutarının %5'i oranında gecikme cezası faturadan kesilir.",
            metadata={"source": "SLA_Politikasi_2026.pdf", "section": "4.2"}
        ),
        Document(
            page_content="Tedarikçi Teslimat Gecikme Politikası (Madde 4.3): 7 günü aşan kritik gecikmelerde sipariş tutarının %12'si oranında ceza uygulanır ve tedarikçi 'Riskli Tedarikçi' statüsüne alınır.",
            metadata={"source": "SLA_Politikasi_2026.pdf", "section": "4.3"}
        ),
        Document(
            page_content="Mücbir Sebep İstisnası (Madde 5.1): Doğal afet veya resmi makamlarca belgelenen gümrük grevleri dışındaki (stok yetersizliği, üretim arızası, araç arızası) gecikmeler mücbir sebep sayılmaz.",
            metadata={"source": "SLA_Politikasi_2026.pdf", "section": "5.1"}
        ),
    ]

    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    Chroma.from_documents(
        documents=policies,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )
    print(f"Chroma vektör veritabanı oluşturuldu: {CHROMA_PATH}")

if __name__ == "__main__":
    seed_sqlite()
    seed_vector_db()# Örnek ERP veritabanı ve politika verisi üretici
