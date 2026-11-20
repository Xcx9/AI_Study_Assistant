from datetime import datetime
import uuid
from app.models.document import Status
from app.services.document_creator import DocumentCreator
from app.services.extraction_service import ExtractionService
from app.services.repositories.document_repository import DocumentRepository

class UploadService:
    def __init__(self, repository=None, extraction=None, creator=None):
        self.storage_manager = repository if repository is not None else DocumentRepository()
        self.document_creator = creator if creator is not None else DocumentCreator()
        self.extraction_manager = extraction if extraction is not None else ExtractionService()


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
        status = 1
        extracted = self.extraction_manager.extract_text(self.file_id, file)
        self.storage_manager.add(extracted)
        return Status(status)
