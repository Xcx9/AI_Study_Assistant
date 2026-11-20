from app.models.document import *
from uuid import UUID
from datetime import datetime

class DocumentCreator:
    def create_document(self, *,
    id: UUID,
    filename: str,
    status: Status,
    uploaded_at: datetime,
    file_path: str,
    )\
            -> Document:
                return Document(
                    id=id,
                    filename=filename,
                    status=status,
                    uploaded_at=uploaded_at,
                    file_path=file_path
                )

    def create_document_content(self,  *,
    file_id: UUID,
    raw: str,
    pages: list[str],
    clean: str,
    page_count: int,
    file_path: str,
    ) \
        -> DocumentContent:
            return DocumentContent(
                id=file_id,
                raw=raw,
                pages=pages,
                clean=clean,
                page_count=page_count,
                file_path=file_path,
                )
