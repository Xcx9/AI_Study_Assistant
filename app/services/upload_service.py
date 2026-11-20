from datetime import datetime
import uuid
from app.models.document import Status
from app.services.document_creator import DocumentCreator
from app.services.extraction_service import ExtractionService
from app.services.repositories.document_repository import DocumentRepository

class UploadService:
    def __init__(self, repository = DocumentRepository(), extraction = ExtractionService(), creator = DocumentCreator()):
        self.storage_manager = repository
        self.document_creator = creator
        self.extraction_manager = extraction


    def upload(self, file):
        self.file_id = uuid.uuid4()
        status = self.validate(file)
        if status == Status.READY:
            document = self.document_creator.create_document(
                id=self.file_id,
                filename=file,
                status=status,
                uploaded_at=datetime.now(),
                file_path=str(file),
            )
            self.storage_manager.add(document)
        return status


    def validate(self, file):
        # Обращение к функции обратботки, получаем status
        status = 1
        extracted = self.extraction_manager.extract_text(self.file_id, file)
        self.storage_manager.add(extracted)
        return Status(status)
