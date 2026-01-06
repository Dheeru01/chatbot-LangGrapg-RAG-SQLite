from tools.gemini import GeminiClient
from tools.confidence import ConfidenceChecker
from tools.web_rag import WebRAG
from tools.cache import Cache
from config.settings import CONFIDENCE_THRESHOLD


class MCPServer:
    def __init__(self):
        self.gemini = GeminiClient()
        self.confidence = ConfidenceChecker()
        self.web_rag = WebRAG()
        self.cache = Cache()


    # Heuristic: time-sensitive queries

    def _needs_fresh_info(self, question: str) -> bool:
        keywords = [
            "latest", "news", "recent", "update",
            "today", "current", "2024", "2025"
        ]
        q = question.lower()
        return any(k in q for k in keywords)


    # NON-STREAMING

    def handle_query(self, question: str) -> str:
        question = question.strip()
        if not question:
            return "Please enter a valid question."

        is_fresh_query = self._needs_fresh_info(question)

        # Cache (SKIP for fresh/news queries)
        if not is_fresh_query:
            cached_answer = self.cache.get(question)
            if cached_answer:
                return cached_answer

        # Initial Gemini + confidence
        answer, confidence = self.gemini.answer_with_confidence(question)

        # Decide Web-RAG
        needs_rag = (
            confidence < CONFIDENCE_THRESHOLD
            or self.confidence.is_uncertain(answer)
            or is_fresh_query
        )

        if needs_rag:
            context, sources = self.web_rag.retrieve_context(question)

            if context:
                answer = self.gemini.answer_with_context(
                    question=question,
                    context=context
                )

                if sources:
                    answer += "\n\nSources:\n"
                    for url in sources:
                        answer += f"- {url}\n"

        # Cache result (ONLY if not fresh query)
        if not is_fresh_query:
            self.cache.set(question, answer)

        return answer


    # STREAMING

    def handle_query_stream(self, question: str):
        question = question.strip()
        if not question:
            yield "Please enter a valid question."
            return

        is_fresh_query = self._needs_fresh_info(question)

        # Cache (SKIP for fresh/news queries)
        if not is_fresh_query:
            cached_answer = self.cache.get(question)
            if cached_answer:
                yield cached_answer
                return

        # Initial Gemini (non-stream for routing)
        answer, confidence = self.gemini.answer_with_confidence(question)

        needs_rag = (
            confidence < CONFIDENCE_THRESHOLD
            or self.confidence.is_uncertain(answer)
            or is_fresh_query
        )

        full_answer = ""

        # Web-RAG streaming
        if needs_rag:
            context, sources = self.web_rag.retrieve_context(question)

            if context:
                for token in self.gemini.stream_answer_with_context(
                    question=question,
                    context=context
                ):
                    full_answer += token
                    yield token

                if sources:
                    citation_block = "\n\nSources:\n"
                    for url in sources:
                        citation_block += f"- {url}\n"

                    full_answer += citation_block
                    yield citation_block
            else:
                full_answer = answer
                yield answer

        # LLM-only streaming
        else:
            for token in self.gemini.stream_answer(question):
                full_answer += token
                yield token

        # Cache final answer (ONLY if not fresh query)
        if not is_fresh_query:
            self.cache.set(question, full_answer)
