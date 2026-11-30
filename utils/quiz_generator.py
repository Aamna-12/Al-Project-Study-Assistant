import re
from random import sample, shuffle

def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) >= 8]

def generate_quiz(text, count=5):
    sentences = _sentences(text)
    if len(sentences) < 3:
        return [{
            "question": "Not enough text was found to generate a quiz.",
            "options": ["Upload a longer document.", "Try again.", "Add more notes.", "None"],
            "answer": "Upload a longer document."
        }]

    chosen = sample(sentences, min(count, len(sentences)))
    quiz = []
    for idx, sentence in enumerate(chosen):
        words = sentence.split()
        # Select a reasonably informative word as the missing answer.
        candidates = [w.strip(".,:;()[]{}") for w in words if len(w.strip(".,:;()[]{}")) > 5]
        if not candidates:
            continue
        answer = candidates[len(candidates)//2]
        pattern = re.compile(re.escape(answer), re.IGNORECASE)
        question = pattern.sub("_____", sentence, count=1)

        pool = []
        for other in sentences:
            for w in other.split():
                clean = w.strip(".,:;()[]{}")
                if len(clean) > 5 and clean.lower() != answer.lower():
                    pool.append(clean)
        distractors = []
        for w in pool:
            if w.lower() not in {d.lower() for d in distractors}:
                distractors.append(w)
            if len(distractors) == 3:
                break

        if len(distractors) < 3:
            continue
        options = [answer] + distractors
        shuffle(options)
        quiz.append({
            "question": question,
            "options": options,
            "answer": answer
        })
    return quiz
