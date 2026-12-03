from app.models.document import *

class DocumentRepository:
    def __init__(self):
        self.keys = ['id']
        self.docs = {}
        self.docs_content = {}

    def check_existence(self, file_id):
        if file_id in self.docs.keys(): return True
        else: raise Exception("Document doesn't exist in DB")

    def add(self, doc: Document | DocumentContent):
        if type(doc) == Document:
            if doc.id in self.docs:
                raise ValueError("ID already exist")
            self.docs[doc.id] = doc
        if type(doc) == DocumentContent:
            if doc.id in self.docs_content:
                raise ValueError("ID already exist")
            self.docs_content[doc.id] = doc

    def delete(self, document_id: UUID):
        del self.docs[document_id]
        self.docs_content.pop(document_id, None)

    def get_document(self, document_id: UUID):
        return self.docs[document_id]

    def get_document_content(self, document_id: UUID):
        return self.docs_content[document_id]

    def get_all_documents(self):
        return self.docs

    def get_all_documents_content(self):
        return self.docs_content
