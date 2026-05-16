from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import uuid

from chatBoat.app.DocumentDto import DocumentDto
from chat_pipeline import ChatPipeline
from workflow import DocumentPipeline

app = FastAPI()

# Pipelines
chat_pipeline = ChatPipeline()
doc_pipeline = DocumentPipeline()


# -------------------- MODELS --------------------
class ChatRequest(BaseModel):
    question: str
    session_id: str | None = None
    document_name: str | None = None


class ChatResponse(BaseModel):
    answer: str
    session_id: str


# -------------------- CHAT --------------------
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    session_id = request.session_id

    if not session_id:
        session_id = str(uuid.uuid4())
        chat_pipeline.db.create_conversation(session_id)

    answer = chat_pipeline.ask(
        request.question,
        session_id,
        request.document_name
    )

    return ChatResponse(answer=answer, session_id=session_id)


# -------------------- GET DATA --------------------
@app.get("/sessions")
async def get_created_sessions():
    return chat_pipeline.db.get_all_conversations()


@app.get("/documents")
async def get_created_document_names():
    return chat_pipeline.db.get_all_document_names()


# -------------------- UPLOAD --------------------
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        file_bytes = await file.read()

        document = DocumentDto(
            document_type=file.filename.split(".")[-1].lower(),
            file_path=file.filename
        )

        result = doc_pipeline.process_document(document, file_bytes)

        return {
            "status": "success",
            "filename": file.filename,
            "chunks": result.get("chunks", 0)
        }

    except Exception as e:
        return {"error": str(e)}