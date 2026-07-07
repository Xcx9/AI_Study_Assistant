from pypdf import PdfReader
from app.models.document import Document, Status
import uuid
from datetime import datetime

class ExtractionService:
    def __init__(self):
        pass

    def extract_text(self, storage_manager, file):
        reader = PdfReader(file)
        number_of_pages = len(reader.pages)
        pages = reader.pages
        text = ''.join([page.extract_text() for page in pages])
        document = Document(uuid.uuid4(), file, Status(2), datetime.now(), len(file), f"/app/services/repositories/document_repository/{file}")
        storage_manager.add(document)
        return document

