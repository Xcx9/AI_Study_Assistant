from pathlib import Path

from app.models.document import *
import psycopg

class DocumentRepository:
    def __init__(self):
        self.docs = {}
        self.docs_content = {}

    def check_existence(self, file_id):
        if file_id in self.docs.keys(): return True
        else: raise Exception("Document doesn't exist in DB")

    def add(self, doc: Document | DocumentContent) -> None:
        if isinstance(doc, Document):
            storage = self.docs
        elif isinstance(doc, DocumentContent):
            storage = self.docs_content
        else:
            raise TypeError("Expected Document or DocumentContent")

        if doc.id in storage:
            raise ValueError("Id already exists")

        storage[doc.id] = doc

    def delete(self, file_id: UUID) -> None:
        if file_id not in self.docs:
            raise KeyError("Document not found")
        del self.docs[file_id]
        self.docs_content.pop(file_id, None)

    def get_document(self, file_id: UUID) -> Document:
        if file_id not in self.docs:
            raise KeyError("Document not found")
        return self.docs[file_id]

    def get_document_content(self, file_id: UUID) -> DocumentContent:
        if file_id not in self.docs_content:
            raise KeyError("Document content not found")
        return self.docs_content[file_id]

    def get_all_documents(self):
        return self.docs

    def get_all_documents_content(self):
        return self.docs_content

    def list_documents(self):
        with psycopg.connect() as conn:
            script = Path("database/docs_db.sql").read_text("utf-8")
            response = conn.execute(script)
            return response.fetchall()

