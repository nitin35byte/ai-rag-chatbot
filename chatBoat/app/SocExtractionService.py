from abc import ABC, abstractmethod
from chatBoat.app.DocumentDto import DocumentDto

class SocExtractionService(ABC):
    @abstractmethod
    def extract(self, document: DocumentDto) -> str:
        pass