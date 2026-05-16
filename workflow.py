from chatBoat.impl.documentExtraction import DocumentExtractor
from chatBoat.impl.chunking import TextChunker
from chatBoat.impl.embedding import EmbeddingService
from DbContext.sql import MySQLService
import os
class DocumentPipeline:

    def __init__(self):
        self.extractor = DocumentExtractor()
        self.chunker = TextChunker()
        self.embedding_service = EmbeddingService()
        self.db = MySQLService()

    def process_document(self, document, file_bytes):
        # 1. Extract text
        text = self.extractor.extract_text(document, file_bytes)

        if not text or len(text.strip()) == 0:
            raise ValueError("No text extracted from document")

        # 2. Chunk text
        chunks = self.chunker.chunk_text(text)

        # 3. Generate embeddings
        embeddings = self.embedding_service.get_embeddings_batch(chunks)

        # 4. Store in DB
        document_name = os.path.basename(document.file_path)
        self.db.insert_chunks(document_name, chunks, embeddings)


        return {
            "status": "success",
            "chunks": len(chunks)
        }