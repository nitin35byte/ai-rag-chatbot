from search import VectorSearch
from chat_service import ChatService

# class ChatPipeline:

#     def __init__(self):
#         self.search = VectorSearch()
#         self.chat = ChatService()

#     def ask(self, question):
#         # 1. Get relevant chunks
#         chunks = self.search.search(question)

#         # 2. Generate answer
#         answer = self.chat.get_answer(question, chunks)

#         return answer

# from chatBoat.impl.search import VectorSearch
# from chatBoat.impl.chat_service import ChatService


# class ChatPipeline:

#     def __init__(self):
#         self.search = VectorSearch()
#         self.chat = ChatService()

#     def ask(self, question, chat_history):
#         # 1. Get relevant chunks from DB
#         chunks = self.search.search(question)

#         # 2. Generate answer using history + context
#         answer = self.chat.get_answer(question, chunks, chat_history)

#         return answer

# from chatBoat.impl.search import VectorSearch
# from chatBoat.impl.chat_service import ChatService
from DbContext.sql import MySQLService


class ChatPipeline:

    def __init__(self):
        self.search = VectorSearch()
        self.chat = ChatService()
        self.db = MySQLService()

    def ask(self, question, session_id, document_name=None):
        chunks = self.search.search(question, document_name)

    def ask(self, question, session_id, document_name=None):

        # 1. Get chat history
        history = self.db.get_last_messages(session_id)

        # 2. Get relevant chunks (WITH FILTER)
        chunks = self.search.search(question, document_name)

        # 3. Generate answer
        answer = self.chat.get_answer(question, chunks, history)

        # 4. Save messages
        self.db.insert_message(session_id, "user", question)
        self.db.insert_message(session_id, "assistant", answer)

        return answer