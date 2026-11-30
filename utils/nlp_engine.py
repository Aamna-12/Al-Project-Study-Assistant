import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class StudyAssistant:

    def __init__(self):
        self.documents = {}
        self.chunks = []

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        self.matrix = None

    def add_document(self, name, text):
        self.documents[name] = text

        # Split document into paragraphs
        paragraphs = [
            p.strip()
            for p in re.split(r"\n{2,}|\n", text)
            if p.strip()
        ]

        # Create chunks from paragraphs
        for paragraph in paragraphs:

            words = paragraph.split()

            if len(words) > 120:

                for i in range(0, len(words), 100):

                    chunk = " ".join(
                        words[i:i + 120]
                    )

                    self.chunks.append(
                        (name, chunk)
                    )

            elif len(words) >= 5:

                self.chunks.append(
                    (name, paragraph)
                )

        # Create TF-IDF matrix
        if self.chunks:

            texts = [
                chunk[1]
                for chunk in self.chunks
            ]

            self.matrix = self.vectorizer.fit_transform(
                texts
            )

    def _rank(self, query, top_k=4):

        if self.matrix is None:
            return []

        # Convert query into TF-IDF vector
        query_vector = self.vectorizer.transform(
            [query]
        )

        # Calculate similarity
        scores = cosine_similarity(
            query_vector,
            self.matrix
        ).flatten()

        # Get highest scoring chunks
        indices = scores.argsort()[::-1][:top_k]

        results = []

        for index in indices:

            if scores[index] > 0:

                name, chunk = self.chunks[
                    int(index)
                ]

                results.append(
                    (
                        name,
                        chunk,
                        float(scores[index])
                    )
                )

        return results

    def answer(self, question):

        ranked = self._rank(
            question,
            4
        )

        if not ranked:

            return (
                "I could not find enough relevant information "
                "in the uploaded notes. Try asking about a topic "
                "that appears in your study material."
            ), []

        sentences = []

        # Extract sentences from relevant chunks
        for _, chunk, _ in ranked:

            parts = re.split(
                r"(?<=[.!?])\s+",
                chunk
            )

            sentences.extend(
                p.strip()
                for p in parts
                if p.strip()
            )

        # Extract important words from question
        question_terms = set(
            re.findall(
                r"[a-zA-Z]{3,}",
                question.lower()
            )
        )

        scored_sentences = []

        # Score sentences based on keyword overlap
        for sentence in sentences:

            terms = set(
                re.findall(
                    r"[a-zA-Z]{3,}",
                    sentence.lower()
                )
            )

            overlap = len(
                question_terms & terms
            )

            scored_sentences.append(
                (
                    overlap,
                    len(sentence),
                    sentence
                )
            )

        # Sort by relevance
        scored_sentences.sort(
            key=lambda x: (x[0], x[1]),
            reverse=True
        )

        # Generate answer
        answer = " ".join(
            sentence
            for _, _, sentence
            in scored_sentences[:5]
        )

        # Find source documents
        sources = list(
            dict.fromkeys(
                name
                for name, _, _ in ranked
            )
        )

        return answer, sources

    def summarize(self, text, max_sentences=7):

        # Split text into sentences
        sentences = [
            sentence.strip()
            for sentence in re.split(
                r"(?<=[.!?])\s+",
                text
            )
            if len(sentence.strip()) > 30
        ]

        # Handle empty documents
        if not sentences:

            return (
                "Not enough text available "
                "to generate a summary."
            )

        # If the document is already short
        if len(sentences) <= max_sentences:

            return " ".join(sentences)

        # Create TF-IDF vectors for sentences
        vectorizer = TfidfVectorizer(
            stop_words="english"
        )

        matrix = vectorizer.fit_transform(
            sentences
        )

        # Calculate importance of each sentence
        # .A1 converts the result into a normal 1-D array
        scores = matrix.sum(
            axis=1
        ).A1

        # Select the most important sentences
        best_indices = scores.argsort(
            )[::-1][:max_sentences]

        # Convert NumPy indexes to Python integers
        best_indices = sorted(
            int(index)
            for index in best_indices
        )

        # Return summary in original order
        return " ".join(
            sentences[index]
            for index in best_indices
        )