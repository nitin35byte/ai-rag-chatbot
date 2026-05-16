

from dotenv import load_dotenv
import os
import json

try:
    import mysql.connector
except ModuleNotFoundError as e:
    raise ModuleNotFoundError(
        "Missing required dependency 'mysql-connector-python'. "
        "Install it with: pip install mysql-connector-python"
    ) from e

# Load environment variables
load_dotenv()

class MySQLService:

    def __init__(self):
        try:
            # Debug (you can remove later)
            print("DB_HOST:", os.getenv("DB_HOST"))
            print("DB_USER:", os.getenv("DB_USER"))
            print("DB_PASSWORD:", os.getenv("DB_PASSWORD"))
            print("DB_NAME:", os.getenv("DB_NAME"))

            # Create connection
            self.conn = mysql.connector.connect(
                host=os.getenv("DB_HOST"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                database=os.getenv("DB_NAME")
            )

            self.cursor = self.conn.cursor()
            print("✅ MySQL Connected Successfully")

        except Exception as e:
            print("❌ Database connection failed:", e)
            raise

    # 🔹 Insert document chunks + embeddings
    def insert_chunks(self, document_name, chunks, embeddings):
        try:
            query = """
            INSERT INTO document_chunks (document_name, chunk_text, embedding)
            VALUES (%s, %s, %s)
            """

            data = [
                (document_name, chunk, json.dumps(emb))
                for chunk, emb in zip(chunks, embeddings)
            ]

            self.cursor.executemany(query, data)
            self.conn.commit()

            print(f"✅ Inserted {len(chunks)} chunks into DB")

        except Exception as e:
            print("❌ Error inserting data:", e)
            self.conn.rollback()
            raise

    # 🔹 Fetch all embeddings (for search later)
    def fetch_all_chunks(self):
        try:
            query = "SELECT id, document_name, chunk_text, embedding FROM document_chunks"
            self.cursor.execute(query)

            results = self.cursor.fetchall()

            formatted_results = []
            for row in results:
                formatted_results.append({
                    "id": row[0],
                    "document_name": row[1],
                    "chunk_text": row[2],
                    "embedding": json.loads(row[3])
                })

            return formatted_results

        except Exception as e:
            print("❌ Error fetching data:", e)
            raise

    # 🔹 Close connection
    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
            print("🔒 MySQL connection closed")

    # Insert message
    def insert_message(self, session_id, role, content):
        query = """
        INSERT INTO messages (session_id, role, content)
        VALUES (%s, %s, %s)
        """
        self.cursor.execute(query, (session_id, role, content))
        self.conn.commit()


    # Get last N messages
    def get_last_messages(self, session_id, limit=6):
        query = """
        SELECT role, content FROM messages
        WHERE session_id = %s
        ORDER BY id DESC
        LIMIT %s
        """
        self.cursor.execute(query, (session_id, limit))
        rows = self.cursor.fetchall()

        # Reverse to maintain order
        rows.reverse()

        return [{"role": r[0], "content": r[1]} for r in rows]
    
    def create_conversation(self, session_id):
        query = """
        INSERT INTO conversations (session_id)
        VALUES (%s)
        """
        self.cursor.execute(query, (session_id,))
        self.conn.commit()

    def get_all_conversations(self):
        query = "SELECT session_id FROM conversations"
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        return [r[0] for r in rows]

    def get_all_document_names(self):
        query = "SELECT DISTINCT document_name FROM document_chunks"
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        return [r[0] for r in rows]
    
    def fetch_chunks_by_document(self, document_name):
        try:
            query = """
            SELECT document_name, chunk_text, embedding
            FROM document_chunks
            WHERE document_name = %s
            """

            self.cursor.execute(query, (document_name,))
            rows = self.cursor.fetchall()

            return [
                {
                    "document_name": r[0],
                    "chunk_text": r[1],
                    "embedding": json.loads(r[2])
                }
                for r in rows
            ]

        except Exception as e:
            print("❌ Error fetching filtered chunks:", e)
            raise    