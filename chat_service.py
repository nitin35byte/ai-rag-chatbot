# from openai import OpenAI

# client = OpenAI()

# class ChatService:

#     def get_answer(self, question, context_chunks):
#         context = "\n\n".join(context_chunks)

#         prompt = f"""
#         Answer the question based ONLY on the context below:

#         Context:
#         {context}

#         Question:
#         {question}
#         """

#         response = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=[
#                 {"role": "user", "content": prompt}
#             ]
#         )

#         return response.choices[0].message.content

# from openai import OpenAI

# client = OpenAI()

# class ChatService:

#     def get_answer(self, question, context_chunks, chat_history):
#         context = "\n\n".join(context_chunks)

#         system_prompt = {
#             "role": "system",
#             "content": "You are a helpful assistant. Answer based only on provided context."
#         }

#         context_message = {
#             "role": "system",
#             "content": f"Context:\n{context}"
#         }

#         # Combine everything
#         messages = [system_prompt, context_message] + chat_history + [
#             {"role": "user", "content": question}
#         ]

#         response = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=messages
#         )

#         return response.choices[0].message.content

from openai import OpenAI

client = OpenAI()


class ChatService:

    def get_answer(self, question, context_chunks, chat_history):
        # Combine retrieved chunks
        context = "\n\n".join([
            f"Document: {c['document_name']}\nContent: {c['chunk_text']}"
            for c in context_chunks
        ])

        # System message
        messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant. Answer ONLY based on provided context."
            }
        ]

        # Add previous chat history
        messages.extend(chat_history)

        # Add current question with context
        messages.append({
            "role": "user",
            "content": f"""
Context:
{context}

Question:
{question}
"""
        })

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )

        return response.choices[0].message.content