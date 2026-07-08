from app.models.document import *
from datetime import datetime

class DocumentCreator(Document, DocumentContent):
    def __init__(self):
        pass

    def create_document(self, *args: [uuid, str, Status, datetime, str]):
        doc = Document(*args)
        return doc

    def create_document_content(self, *args: [uuid, str, list, str, int, str]):
        document_content = DocumentContent(*args)
        return document_content
