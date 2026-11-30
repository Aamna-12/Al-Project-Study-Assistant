"""
AI-Powered Personal Study Assistant
Frontend: Streamlit | Backend: Python
Document Processing: pypdf / python-docx
NLP: Scikit-learn (TF-IDF) + Sentence-Transformers (embeddings)
AI: Anthropic Claude (optional) for grounded Q&A answers
Database: SQLite
Visualization: Plotly + Matplotlib

Run with:  streamlit run app.py
"""

import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils import database as db
from utils import document_processor as dp
from utils import nlp_engine as nlp
from utils import quiz_generator as qg
from utils import visualizations as viz

st.set_page_config(page_title="AI Study Assistant", page_icon="📚", layout="wide")

db.init_db()

# ---------------- Session state ----------------
if "chunk_texts" not in st.session_state:
    st.session_state.chunk_texts = []
if "chunk_embeddings" not in st.session_state:
    st.session_state.chunk_embeddings = None
if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = []
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False


def refresh_embeddings_from_db():
    """Rebuild the in-memory embedding index from everything stored in SQLite."""
    all_chunks = db.get_all_chunks_with_doc()
    texts = [c[1] for c in all_chunks]
    st.session_state.chunk_texts = texts
    if texts:
        with st.spinner("Building semantic index..."):
            st.session_state.chunk_embeddings = nlp.build_embeddings(texts)
    else:
        st.session_state.chunk_embeddings = None


# ---------------- Sidebar ----------------
st.sidebar.title("📚 Study Assistant")
st.sidebar.markdown("---")
api_key = st.sidebar.text_input(
    "Anthropic API Key (optional)",
    type="password",
    help="Bina key ke bhi kaam karega — extractive answers milenge apne notes se. Key doge to LLM natural-language answers dega.",
)
st.sidebar.markdown("---")
st.sidebar.caption("Documents loaded:")
docs = db.get_all_documents()
if docs:
    for d in docs:
        col1, col2 = st.sidebar.columns([4, 1])
        col1.write(f"📄 {d['filename']} ({d['num_chunks']} chunks)")
        if col2.button("🗑️", key=f"del_{d['id']}"):
            db.delete_document(d["id"])
            st.rerun()
else:
    st.sidebar.write("Koi document upload nahi hai abhi.")

if st.session_state.chunk_embeddings is None and docs:
    refresh_embeddings_from_db()

tab1, tab2, tab3, tab4 = st.tabs(["📤 Upload Notes", "💬 Ask Questions", "📝 Quiz Me", "📊 Progress Dashboard"])

# ============================================================
# TAB 1: Upload & Process
# ============================================================
with tab1:
    st.header("Upload Your Study Material")
    st.write("PDF, DOCX ya TXT files upload karo — text extract, clean aur chunk hoga automatically.")

    uploaded_files = st.file_uploader(
        "Choose files", type=["pdf", "docx", "txt"], accept_multiple_files=True
    )

    chunk_size = st.slider("Chunk size (words)", 100, 1000, 500, step=50)
    overlap = st.slider("Chunk overlap (words)", 0, 200, 80, step=10)

    if uploaded_files and st.button("Process Files", type="primary"):
        progress_bar = st.progress(0)
        for i, uploaded_file in enumerate(uploaded_files):
            try:
                file_bytes = uploaded_file.read()
                full_text, chunks = dp.process_uploaded_file(
                    uploaded_file.name, file_bytes, chunk_size=chunk_size, overlap=overlap
                )
                if not chunks:
                    st.warning(f"{uploaded_file.name}: koi readable text nahi mila.")
                    continue

                doc_id = db.add_document(uploaded_file.name, len(chunks), len(full_text))
                db.add_chunks(doc_id, chunks)
                db.log_study_session(uploaded_file.name, "Upload")
                st.success(f"✅ {uploaded_file.name} — {len(chunks)} chunks banaye gaye")
            except Exception as e:
                st.error(f"{uploaded_file.name} process karne mein error: {e}")
            progress_bar.progress((i + 1) / len(uploaded_files))

        refresh_embeddings_from_db()
        st.rerun()

    st.markdown("---")
    documents = db.get_all_documents()
    if documents:
        st.subheader("Documents Overview")
        fig = viz.documents_overview_matplotlib(documents)
        if fig:
            st.pyplot(fig)

# ============================================================
# TAB 2: Ask Questions (semantic search + optional LLM)
# ============================================================
with tab2:
    st.header("Ask Questions From Your Notes")

    if not st.session_state.chunk_texts:
        st.info("Pehle 'Upload Notes' tab mein kuch documents upload karo.")
    else:
        query = st.text_input("Apna sawaal yahan likho:", placeholder="e.g. What is a Stacking Classifier?")
        top_k = st.slider("Kitne sources dikhane hain", 1, 8, 4)

        if query and st.button("Get Answer", type="primary"):
            with st.spinner("Searching your notes..."):
                result = nlp.answer_question(
                    query,
                    st.session_state.chunk_texts,
                    st.session_state.chunk_embeddings,
                    api_key=api_key,
                    top_k=top_k,
                )
            db.log_study_session("Q&A", "Ask Question")

            mode = result.get("mode", "extractive")
            if mode == "llm":
                st.success("🤖 AI-generated answer (grounded in your notes):")
            elif mode == "extractive_fallback":
                st.warning("LLM call fail hui — extractive fallback dikha raha hoon.")
                if "error" in result:
                    with st.expander("Error detail"):
                        st.code(result["error"])
            else:
                st.info("📌 Extractive answer (add an API key in the sidebar for AI-generated answers):")

            st.write(result["answer"])

            with st.expander(f"📚 Top {len(result['sources'])} matching sources"):
                for text, score in result["sources"]:
                    st.markdown(f"**Similarity: {score:.2f}**")
                    st.write(text)
                    st.markdown("---")

# ============================================================
# TAB 3: Quiz Generator
# ============================================================
with tab3:
    st.header("Test Yourself")

    if not st.session_state.chunk_texts:
        st.info("Pehle 'Upload Notes' tab mein kuch documents upload karo.")
    else:
        doc_options = ["All Documents"] + [d["filename"] for d in db.get_all_documents()]
        selected_doc = st.selectbox("Quiz kis document se banayein?", doc_options)
        num_q = st.slider("Number of questions", 3, 15, 5)

        if st.button("Generate Quiz", type="primary"):
            if selected_doc == "All Documents":
                source_chunks = st.session_state.chunk_texts
            else:
                matched_doc = next(d for d in db.get_all_documents() if d["filename"] == selected_doc)
                source_chunks = db.get_chunks_for_doc(matched_doc["id"])

            with st.spinner("Generating quiz from your notes..."):
                questions = qg.generate_mcq_questions(source_chunks, num_questions=num_q)

            if not questions:
                st.warning("Quiz banane ke liye enough distinct content nahi mila. Bada document try karo.")
            else:
                st.session_state.quiz_questions = questions
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_doc_name = selected_doc

        if st.session_state.quiz_questions:
            st.markdown("---")
            for i, q in enumerate(st.session_state.quiz_questions):
                st.subheader(f"Q{i+1}. {q['question']}")
                st.session_state.quiz_answers[i] = st.radio(
                    "Choose one:", q["options"], key=f"quiz_q_{i}", index=None
                )

            if st.button("Submit Quiz", type="primary"):
                score = sum(
                    1 for i, q in enumerate(st.session_state.quiz_questions)
                    if st.session_state.quiz_answers.get(i) == q["correct_answer"]
                )
                total = len(st.session_state.quiz_questions)
                st.session_state.quiz_submitted = True

                db.log_quiz_result(
                    st.session_state.get("quiz_doc_name", "Unknown"), score, total
                )
                db.log_study_session(
                    st.session_state.get("quiz_doc_name", "Unknown"), "Quiz"
                )

                st.success(f"🎯 Score: {score}/{total} ({score/total*100:.0f}%)")
                for i, q in enumerate(st.session_state.quiz_questions):
                    user_ans = st.session_state.quiz_answers.get(i)
                    correct = q["correct_answer"]
                    if user_ans == correct:
                        st.write(f"✅ Q{i+1}: Correct ({correct})")
                    else:
                        st.write(f"❌ Q{i+1}: Tumne diya '{user_ans}', sahi jawab: '{correct}'")

# ============================================================
# TAB 4: Progress Dashboard
# ============================================================
with tab4:
    st.header("Your Study Progress")

    quiz_history = db.get_quiz_history()
    sessions = db.get_study_sessions()

    col1, col2, col3 = st.columns(3)
    col1.metric("Documents Uploaded", len(db.get_all_documents()))
    col2.metric("Quizzes Taken", len(quiz_history))
    avg_score = (
        sum(q["score"] / q["total_questions"] for q in quiz_history) / len(quiz_history) * 100
        if quiz_history else 0
    )
    col3.metric("Average Quiz Score", f"{avg_score:.0f}%")

    st.markdown("---")

    if quiz_history:
        fig1 = viz.quiz_score_trend(quiz_history)
        if fig1:
            st.plotly_chart(fig1, use_container_width=True)

        fig2 = viz.quiz_score_by_doc(quiz_history)
        if fig2:
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Abhi tak koi quiz nahi diya — 'Quiz Me' tab try karo.")

    if sessions:
        fig3 = viz.study_activity_pie(sessions)
        if fig3:
            st.plotly_chart(fig3, use_container_width=True)
