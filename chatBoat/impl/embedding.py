from langchain_openai import OpenAIEmbeddings
# #from langchain_chroma import Chroma
# from langchain_core.documents import Document
from dotenv import load_dotenv

load_dotenv()

class EmbeddingService:

    def __init__(self):
        self.model = OpenAIEmbeddings(
            model="text-embedding-3-small"
        )

    # Single text embedding
    def get_embedding(self, text: str):
        return self.model.embed_query(text)

    # Batch embeddings
    def get_embeddings_batch(self, chunks: list[str]):
        return self.model.embed_documents(chunks)