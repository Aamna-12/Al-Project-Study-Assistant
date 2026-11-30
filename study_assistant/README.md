# AI-Powered Personal Study Assistant

Ek Streamlit-based study assistant jo tumhare notes (PDF/DOCX/TXT) se:
- Semantic Q&A (Sentence-Transformers embeddings)
- Auto-generated MCQ quizzes (Scikit-learn TF-IDF keyword extraction)
- Study progress dashboard (SQLite + Plotly/Matplotlib)

deta hai. LLM (Claude) optional hai — API key do to natural-language answers milenge,
nahi to extractive semantic search se hi kaam chal jayega (bilkul free, no internet needed after model download).

## Tech Stack

| Layer | Tool |
|---|---|
| Frontend | Streamlit |
| Backend | Python |
| Document Processing | pypdf, python-docx |
| NLP | Scikit-learn (TF-IDF), Sentence-Transformers |
| AI | Anthropic Claude (optional) |
| Database | SQLite |
| Visualization | Plotly, Matplotlib |

## Setup (Windows / Anaconda / PowerShell)

Tumhare setup ke hisaab se exact commands:

```powershell
# 1. Project folder mein jao (ya zip extract karke)
cd C:\Users\mshiv\study_assistant

# 2. Naya conda environment banao
conda create -n study_assistant python=3.11 -y
conda activate study_assistant

# 3. Dependencies install karo
pip install -r requirements.txt

# 4. App run karo
streamlit run app.py
```

Browser automatically khulega `http://localhost:8501` pe. Pehli baar sentence-transformers
model download hoga (~90MB, ek baar internet chahiye), uske baad offline bhi chalega.

## Optional: LLM-powered answers

Sidebar mein apna Anthropic API key daal do (https://console.anthropic.com/ se milega).
Key ke bina bhi app pura kaam karega — extractive mode mein.

## Project Structure

```
study_assistant/
├── app.py                     # Main Streamlit app (4 tabs)
├── requirements.txt
├── utils/
│   ├── database.py            # SQLite: documents, chunks, quiz history, sessions
│   ├── document_processor.py  # PDF/DOCX/TXT extraction + chunking
│   ├── nlp_engine.py          # Embeddings + semantic search + optional LLM call
│   ├── quiz_generator.py      # TF-IDF based MCQ generation
│   └── visualizations.py      # Plotly + Matplotlib charts
└── data/
    └── study_assistant.db     # Auto-created SQLite DB (persists your data)
```

## How each tab works

1. **Upload Notes** — PDF/DOCX/TXT upload karo → text extract + chunk hota hai → SQLite mein store hota hai.
2. **Ask Questions** — Apna sawaal likho → sentence-transformers embeddings se sabse relevant chunks dhundhe jaate hain → (agar API key hai) Claude un chunks se natural answer banata hai.
3. **Quiz Me** — Kisi bhi document se MCQ quiz auto-generate hoti hai (TF-IDF se important keywords nikaal ke fill-in-the-blank banaye jaate hain, distractors doosre chunks se).
4. **Progress Dashboard** — Quiz scores over time, per-document average score, study activity breakdown — sab SQLite se aata hai.

## Possible extensions (agar aage badhana ho)

- Spaced-repetition scheduling (SM-2 algorithm) for flashcards
- Voice input for questions (speech_recognition library)
- Multi-user login
- Export quiz results as PDF report
