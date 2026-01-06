import faiss
import numpy as np


class Retriever:
    def __init__(self, embedding_dim: int):
        self.index = faiss.IndexFlatIP(embedding_dim)
        self.text_chunks = []
    def add(self, embeddings: np.ndarray, texts: list[str]):
        self.index.add(embeddings)
        self.text_chunks.extend(texts)
    
    def search(self, query_embedding: np.ndarray, top_k: int):
        scores, indices = self.index.search(query_embedding, top_k)
        return [self.text_chunks[i] for i in indices[0] if i < len(self.text_chunks)]