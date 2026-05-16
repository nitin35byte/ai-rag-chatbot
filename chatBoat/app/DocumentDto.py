from pydantic import BaseModel , Field
from typing import Literal

class DocumentDto(BaseModel):
    document_type: Literal["pdf", "docx", "txt", "csv", "ppt", "image","json","doc"] = Field(..., description="Type of the document (pdf, docx, txt, csv, ppt, image, json)")
    file_path: str
