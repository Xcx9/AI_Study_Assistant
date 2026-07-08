from pypdf import PdfReader
from app.services.document_creator import DocumentCreator

class ExtractionService:
    def __init__(self):
        self.document_creator = DocumentCreator()

    def extract_text(self, file_id, file):
        reader = PdfReader(file)
        number_of_pages = len(reader.pages)
        pages = reader.pages
        text = ''.join([page.extract_text() for page in pages])
        document_content = self.document_creator.create_document_content(file_id, text, text, pages,
            number_of_pages, f"/app/services/repositories/document_repository/{file}")
        return document_content
