# Autonomous Enterprise Data & Ops Agent

LangGraph tabanlı, kendi kendini düzeltebilen (self-correcting) çok ajanlı kurumsal veri analisti.

## Mimari Akış

```mermaid
graph TD
    User([Kullanıcı Sorusu]) --> Planner[Planner / Router Agent]
    Planner -->|Veri Analizi| SQL[SQL Agent]
    Planner -->|Politika / Doküman| RAG[RAG Agent]
    SQL -->|Hata Oluştu| Fix[Self-Correction Döngüsü]
    Fix --> SQL
    SQL -->|Başarılı| Synthesizer[Yanıt Sentezleyici]
    RAG --> Synthesizer
    Synthesizer --> Output([Nihai Rapor])
```

## Kurulum
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```
