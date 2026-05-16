# 1. Load document
# 2. Split into chunks
# 3. Create embeddings
# 4. Store in pgvector
# 5. Create retriever
# 6. On user query:
#       retrieve top-k chunks
#       pass as context to LLM
#       return answer