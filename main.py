from chat_pipeline import ChatPipeline
import uuid

def chat():
    pipeline = ChatPipeline()

    # Unique session per run
    session_id = str(uuid.uuid4())
    pipeline.db.create_conversation(session_id)

    print("Welcome to the ChatBot! Type 'exit' to end the conversation.")

    while True:
        question = input("\nAsk something (or 'exit'): ")

        if question.lower() == "exit":
            break

        print("Processing your question...")

        answer = pipeline.ask(question, session_id)

        print("\n🤖 Answer:", answer)


if __name__ == "__main__":
    chat()