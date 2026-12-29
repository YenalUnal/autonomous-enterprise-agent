from langchain_core.tools import tool
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

CHROMA_PATH = "data/chroma_db"

@tool
def search_company_policies(query: str) -> str:
    """Şirketin tedarikçi SLA, gecikme cezası ve mücbir sebep politikalarında arama yapar."""
        embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vectorstore = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings
    )
    docs = vectorstore.similarity_search(query, k=3)
    if not docs:
        return "İlgili bir politika maddesi bulunamadı."

    results = []
    for doc in docs:
        source = doc.metadata.get("source", "Bilinmiyor")
        section = doc.metadata.get("section", "-")
        results.append(f"[{source} - Bölüm {section}]: {doc.page_content}")

    return "\n\n".join(results)# Vektör arama araçları
