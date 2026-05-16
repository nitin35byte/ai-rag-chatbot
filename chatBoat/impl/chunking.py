from langchain_text_splitters import RecursiveCharacterTextSplitter
# class ChunkingService:
#     def chunk_text(self, extracted_text:str):
#         splitter = RecursiveCharacterTextSplitter(
#             chunk_size=1000,
#             chunk_overlap=200
#         )
#         return splitter.split_text(extracted_text)
class TextChunker:

    def chunk_text(self, text: str, chunk_size=300, overlap=50):
        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start += chunk_size - overlap

        return chunks