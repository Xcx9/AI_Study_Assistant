from app.models.document import Document


class DocumentRepository:
    def __init__(self):
        self.data = {}

    def check_existance(self, id):
        if id in self.data.keys(): return True
        else: raise Exception("Document doesn't exist in DB")

    def add(self, doc: Document):
        if doc.id in self.data.keys(): raise Exception("Id already in DB")
        self.data[doc.id] = doc

    def delete(self, document):
        self.check_existance(document)
        del self.data[document.id]

    def get_by_id(self, id):
        self.check_existance(id)
        return self.data[id]

    def get_all(self):
        return self.data