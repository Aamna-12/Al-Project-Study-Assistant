import streamlit as st
from utils.document_loader import extract_text_from_file
from utils.nlp_engine import StudyAssistant
from utils.quiz_generator import generate_quiz
from utils.storage import init_db, save_quiz_result, get_stats

st.set_page_config(page_title="AI Personal Study Assistant", page_icon="🎓", layout="wide")
init_db()

st.title("🎓 AI-Powered Personal Study Assistant")
st.caption("Upload study material, ask questions, summarize notes, and generate quizzes.")

if "assistant" not in st.session_state:
    st.session_state.assistant = StudyAssistant()
if "documents" not in st.session_state:
    st.session_state.documents = {}

with st.sidebar:
    st.header("📚 Study Material")
    uploaded = st.file_uploader(
        "Upload PDF, TXT or DOCX",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True,
    )

    if uploaded:
        for file in uploaded:
            if file.name not in st.session_state.documents:
                text = extract_text_from_file(file)
                st.session_state.documents[file.name] = text
                st.session_state.assistant.add_document(file.name, text)

    st.divider()
    stats = get_stats()
    st.metric("Quizzes completed", stats["quizzes"])
    st.metric("Average score", f'{stats["average"]:.1f}%')

if not st.session_state.documents:
    st.info("👈 Upload your study notes to begin.")
    st.markdown("""
    ### What this project can do
    - 🔎 Answer questions from uploaded notes
    - 📝 Create concise summaries
    - ❓ Generate MCQ quizzes
    - 📊 Track quiz performance
    """)
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(
    ["💬 Ask AI", "📝 Summarize", "❓ Quiz Generator", "📊 Dashboard"]
)

with tab1:
    st.subheader("Ask a question")
    question = st.text_input("Example: What is supervised learning?")
    if st.button("Get Answer", type="primary") and question.strip():
        answer, sources = st.session_state.assistant.answer(question)
        st.write(answer)
        if sources:
            st.caption("Relevant material: " + ", ".join(sources))

with tab2:
    st.subheader("Summarize your notes")
    selected = st.selectbox("Choose a document", list(st.session_state.documents))
    if st.button("Generate Summary"):
        summary = st.session_state.assistant.summarize(st.session_state.documents[selected])
        st.write(summary)

with tab3:
    st.subheader("Generate an MCQ quiz")
    selected = st.selectbox("Quiz from", list(st.session_state.documents), key="quiz_doc")
    num_questions = st.slider("Number of questions", 3, 10, 5)
    if st.button("Generate Quiz", type="primary"):
        quiz = generate_quiz(st.session_state.documents[selected], num_questions)
        st.session_state.quiz = quiz
        st.session_state.quiz_doc = selected

    if "quiz" in st.session_state:
        score = 0
        for i, q in enumerate(st.session_state.quiz):
            answer = st.radio(
                f"{i+1}. {q['question']}",
                q["options"],
                key=f"q_{i}",
            )
            q["selected"] = answer
        if st.button("Submit Quiz"):
            for q in st.session_state.quiz:
                if q.get("selected") == q["answer"]:
                    score += 1
            total = len(st.session_state.quiz)
            percentage = score / total * 100
            save_quiz_result(st.session_state.quiz_doc, score, total)
            st.success(f"Your score: {score}/{total} ({percentage:.1f}%)")
            st.balloons()

with tab4:
    st.subheader("Study Dashboard")
    stats = get_stats()
    c1, c2, c3 = st.columns(3)
    c1.metric("Quizzes completed", stats["quizzes"])
    c2.metric("Average score", f'{stats["average"]:.1f}%')
    c3.metric("Questions answered", stats["questions"])
    st.markdown("### Uploaded documents")
    for name, text in st.session_state.documents.items():
        st.write(f"📄 **{name}** — {len(text.split())} words")
