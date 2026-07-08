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
        if doc.id in self.docs.keys(): raise Exception("Id already in DB")
        if type(doc) == Document: self.docs[doc.id] = doc
        if type(doc) == DocumentContent: self.docs_content[doc.id] = doc

    def delete(self, document):
        self.check_existence(document)
        del self.docs[document.id]
        del self.docs_content[document.id]

    def get_document(self, key=id):
        if key in self.keys:
            self.check_existence(key)
            return self.docs[key]
        else: raise Exception(f"Not developed yet.\nKeys: {self.keys}")

    def get_document_content(self, key=id):
        if key in self.keys:
            self.check_existence(key)
            return self.docs_content[key]
        else: raise Exception(f"Not developed yet.\nKeys: {self.keys}")

    def get_all_documents(self):
        return self.docs

    def get_all_documents_content(self):
        return self.docs_content
