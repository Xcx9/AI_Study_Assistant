from datetime import datetime
import uuid
from app.models.document import Status, Document
from app.services import extraction_service
from app.services.extraction_service import ExtractionService

class UploadService:
    def __init__(self, repository, extraction = ExtractionService()):
        self.storage_manager = repository
        self.extraction_manager = extraction

    def upload(self, file):
        status = self.validate(file)
        self.create_document(file, status)
        return status


    def validate(self, file):
        # Обращение к функции обратботки, получаем status
        status = 1
        extracted = self.extraction_manager.extract_text(self.storage_manager, file)
        return Status(status)





    # def make_document(self):
    #     db.add(Document(self.id, self.filename, self.status, datetime.now(), self.page_count))


