import logging
import json
import pandas as pd
from io import BytesIO
from PIL import Image
import pytesseract
from docx import Document
from PyPDF2 import PdfReader

from chatBoat.app.DocumentDto import DocumentDto
from chatBoat.app.SocExtractionService import SocExtractionService

logger = logging.getLogger(__name__)


class DocumentExtractor(SocExtractionService):

    def extract(self, document, file_context):
        return self.extract_text(document, file_context)

    def extract_text(self, document: DocumentDto, file_context: bytes) -> str:
        doc_type = document.document_type.lower()

        try:
            if doc_type == "pdf":
                return self.extract_text_from_pdf(file_context)

            elif doc_type == "docx" or doc_type == "doc":
                return self.extract_text_from_docx(file_context)

            elif doc_type == "txt":
                return self.extract_text_from_txt(file_context)

            elif doc_type == "csv":
                return self.extract_text_from_csv(file_context)

            elif doc_type == "image":
                return self.extract_text_from_image(file_context)

            elif doc_type == "json":
                return self.extract_text_from_json(file_context)

            else:
                raise ValueError(f"Unsupported file format: {document.document_type}")

        except Exception as e:
            logger.error(f"Error extracting text: {e}")
            return ""

    # ---------------- PDF ----------------
    def extract_text_from_pdf(self, file_context: bytes) -> str:
        try:
            pdf = PdfReader(BytesIO(file_context))
            text = ""

            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"

            return text.strip()

        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""

    # ---------------- DOCX ----------------
    def extract_text_from_docx(self, file_context: bytes) -> str:
        try:
            doc = Document(BytesIO(file_context))
            text = "\n".join([para.text for para in doc.paragraphs])
            return text.strip()

        except Exception as e:
            print(f"Error extracting text from DOCX: {e}")
            return ""

    # ---------------- TXT ----------------
    def extract_text_from_txt(self, file_context: bytes) -> str:
        try:
            return file_context.decode("utf-8")
        except Exception:
            try:
                return file_context.decode("latin-1")
            except Exception as e:
                print(f"Error extracting text from TXT: {e}")
                return ""

    # ---------------- CSV ----------------
    def extract_text_from_csv(self, file_context: bytes) -> str:
        encodings = [
            "utf-8", "latin-1", "iso-8859-1",
            "utf-16", "utf-8-sig", "cp1252"
        ]

        for encoding in encodings:
            try:
                df = pd.read_csv(BytesIO(file_context), encoding=encoding)
                return df.to_string()
            except Exception:
                continue

        print("All encodings failed for CSV")
        return ""

    # ---------------- IMAGE (OCR) ----------------
    def extract_text_from_image(self, file_context: bytes) -> str:
        try:
            image = Image.open(BytesIO(file_context))
            return pytesseract.image_to_string(image)
        except Exception as e:
            print(f"Error extracting text from image: {e}")
            return ""

    # ---------------- JSON ----------------
    def extract_text_from_json(self, file_context: bytes) -> str:
        try:
            data = json.loads(file_context.decode("utf-8"))
            return json.dumps(data, indent=4)
        except Exception as e:
            print(f"Error extracting text from JSON: {e}")
            return ""