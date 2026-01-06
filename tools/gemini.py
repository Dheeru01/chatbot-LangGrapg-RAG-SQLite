from langchain_google_genai import ChatGoogleGenerativeAI
from config.settings import GEMINI_API_KEY, GEMINI_MODEL


class GeminiClient:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,              # e.g. "models/gemini-2.5-flash"
            google_api_key=GEMINI_API_KEY,
            temperature=0,
            streaming=True                  # IMPORTANT for streaming
        )

    # -------------------------------
    # Basic (non-streaming) answer
    # -------------------------------
    def answer(self, question: str) -> str:
        response = self.llm.invoke(question)
        return response.content.strip()

    # ----------------------------------------
    # Answer + confidence self-evaluation
    # ----------------------------------------
    def answer_with_confidence(self, question: str):
        """
        Gemini answers + self-evaluates confidence (0–1)
        """
        prompt = f"""
Answer the question below.
After answering, give a confidence score between 0 and 1.

Format STRICTLY as:
ANSWER:
<your answer>

CONFIDENCE:
<number>

Question:
{question}
"""

        response = self.llm.invoke(prompt).content

        try:
            answer_part = response.split("CONFIDENCE:")[0]
            confidence_part = response.split("CONFIDENCE:")[1]

            answer = answer_part.replace("ANSWER:", "").strip()
            confidence = float(confidence_part.strip())
        except Exception:
            # safety fallback
            answer = response.strip()
            confidence = 0.0

        return answer, confidence

    # ----------------------------------------
    # Answer using retrieved RAG context
    # ----------------------------------------
    def answer_with_context(self, question: str, context: str) -> str:
        prompt = f"""
You are a knowledgeable assistant.
Answer the question using ONLY the context below.
If the context is insufficient, say so clearly.

Context:
{context}

Question:
{question}
"""
        response = self.llm.invoke(prompt)
        return response.content.strip()

    # ----------------------------------------
    # STREAMING: direct answer (no RAG)
    # ----------------------------------------
    def stream_answer(self, question: str):
        """
        Generator that yields tokens for streaming output
        """
        for chunk in self.llm.stream(question):
            if chunk.content:
                yield chunk.content

    # ----------------------------------------
    # STREAMING: answer with RAG context
    # ----------------------------------------
    def stream_answer_with_context(self, question: str, context: str):
        """
        Generator that yields tokens for streaming RAG output
        """
        prompt = f"""
You are a knowledgeable assistant.
Answer the question using ONLY the context below.
If the context is insufficient, say so clearly.

Context:
{context}

Question:
{question}
"""
        for chunk in self.llm.stream(prompt):
            if chunk.content:
                yield chunk.content
