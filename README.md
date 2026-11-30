# AI-Powered Personal Study Assistant

A college mini-project built with Python, Streamlit, NLP and machine-learning techniques.

## Features
- Upload PDF, TXT and DOCX study material
- Question answering from uploaded notes using TF-IDF + cosine similarity
- Extractive notes summarization
- Automatic MCQ generation
- Quiz scoring
- SQLite-based study dashboard

## Project Structure

```text
ai_personal_study_assistant/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── utils/
    ├── __init__.py
    ├── document_loader.py
    ├── nlp_engine.py
    ├── quiz_generator.py
    └── storage.py
```

## Tech Stack
- Python
- Streamlit
- Scikit-learn
- NLP
- TF-IDF
- Cosine Similarity
- PyPDF
- python-docx
- SQLite

## How the system works

1. Student uploads study material.
2. The application extracts text.
3. Text is split into useful chunks.
4. TF-IDF converts text into numerical vectors.
5. Cosine similarity finds the most relevant chunks for a question.
6. The application returns an answer assembled from the most relevant sentences.
7. The same material can be summarized or converted into an MCQ quiz.
8. Quiz results are saved in SQLite.

## Important project note

This version is intentionally designed to run without a paid API key or internet connection after the Python packages are installed. It is a strong baseline for a college mini-project.

For a more advanced final-year version, you can replace the retrieval/answering layer with a transformer/LLM and add embeddings + a vector database.

## Team Division (4 members)
1. Document processing and dataset/material preparation
2. NLP/retrieval and answer generation
3. Quiz generation and evaluation
4. Streamlit UI, SQLite dashboard and testing

## Viva Topics
Be prepared to explain:
- NLP
- Text preprocessing
- TF-IDF
- Cosine similarity
- Information retrieval
- Extractive summarization
- Classification vs retrieval
- Precision/recall
- Train/test data
- Limitations of the current system
- How an LLM/RAG version could improve it
