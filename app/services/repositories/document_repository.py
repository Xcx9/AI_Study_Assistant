from pathlib import Path
from typing import Callable
from uuid import UUID
import os

import psycopg

from app.models.document import Document, DocumentContent, Status


class DocumentRepository:
    """PostgreSQL storage for document metadata and extracted content."""

    def __init__(self, connection_factory: Callable | None = None):
        self._connection_factory = connection_factory or self._default_connection

    @staticmethod
    def _default_connection():
        """Use DATABASE_URL when set, otherwise standard libpq PG* variables."""
        database_url = os.getenv("DATABASE_URL")
        if database_url:
            return psycopg.connect(database_url)
        return psycopg.connect()

    def check_existence(self, file_id: UUID) -> bool:
        with self._connection_factory() as conn:
            row = conn.execute(
                "SELECT EXISTS (SELECT 1 FROM documents WHERE id = %s)",
                (file_id,),
            ).fetchone()
        return bool(row[0])

    def add(self, doc: Document | DocumentContent) -> None:
        """Insert one row. Use save() to persist a document and content atomically."""
        if isinstance(doc, Document):
            with self._connection_factory() as conn:
                conn.execute(
                    """INSERT INTO documents (id, filename, status, uploaded_at, file_path)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (doc.id, doc.filename, doc.status.name, doc.uploaded_at, doc.file_path),
                )
            return
        if isinstance(doc, DocumentContent):
            with self._connection_factory() as conn:
                conn.execute(
                    """INSERT INTO document_contents
                       (document_id, raw, pages, clean, page_count)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (doc.id, doc.raw, doc.pages, doc.clean, doc.page_count),
                )
            return
        raise TypeError("Expected Document or DocumentContent")

    def save(self, document: Document, content: DocumentContent) -> None:
        """Persist metadata and extracted content in one transaction."""
        if document.id != content.id:
            raise ValueError("Document and content IDs must match")

        with self._connection_factory() as conn:
            conn.execute(
                """INSERT INTO documents (id, filename, status, uploaded_at, file_path)
                   VALUES (%s, %s, %s, %s, %s)""",
                (document.id, document.filename, document.status.name,
                 document.uploaded_at, document.file_path),
            )
            conn.execute(
                """INSERT INTO document_contents
                   (document_id, raw, pages, clean, page_count)
                   VALUES (%s, %s, %s, %s, %s)""",
                (content.id, content.raw, content.pages, content.clean, content.page_count),
            )

    def delete(self, file_id: UUID) -> None:
        with self._connection_factory() as conn:
            result = conn.execute("DELETE FROM documents WHERE id = %s", (file_id,))
            if result.rowcount == 0:
                raise KeyError("Document not found")

    def get_document(self, file_id: UUID) -> Document:
        with self._connection_factory() as conn:
            row = conn.execute(
                """SELECT id, filename, status, uploaded_at, file_path
                   FROM documents WHERE id = %s""",
                (file_id,),
            ).fetchone()
        if row is None:
            raise KeyError("Document not found")

        document_id, filename, status_name, uploaded_at, file_path = row
        return Document(
            id=document_id,
            filename=filename,
            status=Status[status_name],
            uploaded_at=uploaded_at,
            file_path=file_path,
        )

    def get_document_content(self, file_id: UUID) -> DocumentContent:
        with self._connection_factory() as conn:
            row = conn.execute(
                """SELECT document_contents.raw, document_contents.pages,
                          document_contents.clean, document_contents.page_count,
                          documents.file_path
                   FROM document_contents
                   JOIN documents ON documents.id = document_contents.document_id
                   WHERE document_contents.document_id = %s""",
                (file_id,),
            ).fetchone()
        if row is None:
            raise KeyError("Document content not found")

        raw, pages, clean, page_count, file_path = row
        return DocumentContent(
            id=file_id,
            raw=raw,
            pages=list(pages),
            clean=clean,
            page_count=page_count,
            file_path=file_path,
        )

    def get_all_documents(self) -> dict[UUID, Document]:
        with self._connection_factory() as conn:
            rows = conn.execute(
                """SELECT id, filename, status, uploaded_at, file_path
                   FROM documents ORDER BY uploaded_at"""
            ).fetchall()
        return {
            row[0]: Document(
                id=row[0], filename=row[1], status=Status[row[2]],
                uploaded_at=row[3], file_path=row[4],
            )
            for row in rows
        }

    def get_all_documents_content(self) -> dict[UUID, DocumentContent]:
        with self._connection_factory() as conn:
            rows = conn.execute(
                """SELECT document_contents.document_id, document_contents.raw,
                          document_contents.pages, document_contents.clean,
                          document_contents.page_count, documents.file_path
                   FROM document_contents
                   JOIN documents ON documents.id = document_contents.document_id
                   ORDER BY documents.uploaded_at"""
            ).fetchall()
        return {
            row[0]: DocumentContent(
                id=row[0], raw=row[1], pages=list(row[2]), clean=row[3],
                page_count=row[4], file_path=row[5],
            )
            for row in rows
        }

    def list_documents(self) -> list[tuple]:
        query_path = Path(__file__).resolve().parents[3] / "database" / "docs_db.sql"
        with self._connection_factory() as conn:
            return conn.execute(query_path.read_text(encoding="utf-8")).fetchall()
