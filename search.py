import numpy as np
from chatBoat.impl.embedding import EmbeddingService
from DbContext.sql import MySQLService


class VectorSearch:

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.db_service = MySQLService()

    def cosine_similarity(self, a, b):
        a = np.array(a)
        b = np.array(b)
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    def search(self, query: str, document_name=None, top_k=5):
        # 1. Query embedding
        query_embedding = self.embedding_service.get_embedding(query)

        # 2. Fetch records (filtered or all)
        if document_name:
            records = self.db_service.fetch_chunks_by_document(document_name)
        else:
            records = self.db_service.fetch_all_chunks()

        # 3. Score similarity
        scored = []
        for record in records:
            score = self.cosine_similarity(query_embedding, record['embedding'])
            scored.append((record, score))

        # 4. Sort by score
        scored.sort(key=lambda x: x[1], reverse=True)

        # 5. Return top chunks WITH document info
        return [
            {
                "document_name": item[0]["document_name"],
                "chunk_text": item[0]["chunk_text"]
            }
            for item in scored[:top_k]
        ]