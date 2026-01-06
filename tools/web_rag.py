from tools.web_search import WebSearch
from tools.web_loader import WebLoader
from tools.embedding import HFEmbedding
from tools.retriever import Retriever
from config.settings import (
    EMBEDDING_MODEL,
    TOP_K_RESULTS,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)


class WebRAG:
    def __init__(self):
        self.searcher = WebSearch()
        self.loader = WebLoader()
        self.embedder = HFEmbedding(EMBEDDING_MODEL)

    def _chunk_text(self, text: str) -> list[str]:
        words = text.split()
        chunks = []

        step = max(1, CHUNK_SIZE - CHUNK_OVERLAP)

        for i in range(0, len(words), step):
            chunk = " ".join(words[i:i + CHUNK_SIZE])
            if len(chunk) > 200:
                chunks.append(chunk)

        return chunks

    def retrieve_context(self, query: str):
        """
        Returns:
            context (str): Retrieved relevant text
            sources (list[str]): Source URLs
        """

        # 1️⃣ Search web
        urls = self.searcher.search(query)
        if not urls:
            return "", []

        # 2️⃣ Load pages
        docs = self.loader.load(urls)
        if not docs:
            return "", []

        # 3️⃣ Chunk documents
        chunks = []
        for doc in docs:
            chunks.extend(self._chunk_text(doc))

        if not chunks:
            return "", []

        # 4️⃣ Embed chunks
        embeddings = self.embedder.embed(chunks)
        dim = embeddings.shape[1]

        # 5️⃣ FAISS retrieval
        retriever = Retriever(dim)
        retriever.add(embeddings, chunks)

        query_embedding = self.embedder.embed([query])
        top_chunks = retriever.search(query_embedding, TOP_K_RESULTS)

        # 6️⃣ Combine context
        context = "\n\n".join(top_chunks)

        # limit sources to top-k
        sources = urls[:TOP_K_RESULTS]

        return context, sources
