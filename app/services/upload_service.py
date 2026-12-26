from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from app.models.document import Status
from app.services.document_creator import DocumentCreator
from app.services.extraction_service import ExtractionService
from app.services.file_storage import FileStorage
from app.services.repositories.document_repository import DocumentRepository


class UploadService:
    def __init__(self, repository=None, extraction=None, creator=None, file_storage=None):
        self.storage_manager = repository if repository is not None else DocumentRepository()
        self.document_creator = creator if creator is not None else DocumentCreator()
        self.extraction_manager = extraction if extraction is not None else ExtractionService()
        self.file_storage = file_storage if file_storage is not None else FileStorage()

    def upload(self, file):
        file_id = uuid4()
        stored_path = self.file_storage.store(file, file_id)
        try:
            document_content = self.extraction_manager.extract_text(file_id, stored_path)
            document = self.document_creator.create_document(
                id=file_id,
                filename=Path(file).name,
                status=Status.READY,
                uploaded_at=datetime.now(timezone.utc),
                file_path=str(stored_path),
            )
            self.storage_manager.save(document, document_content)
        except Exception:
            self.file_storage.remove(stored_path)
            raise
        return Status.READY

    def delete(self, file_id):
        document = self.storage_manager.get_document(file_id)
        deleted_path = self.storage_manager.delete(file_id)
        self.file_storage.remove(deleted_path or document.file_path)
