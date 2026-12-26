from pathlib import Path
from typing import Callable
from uuid import UUID

import psycopg
from psycopg.errors import ForeignKeyViolation, UniqueViolation

from app.db import connect
from app.models.document import Document, DocumentContent, Status
from app.repository_errors import DocumentConflictError, DocumentNotFoundError


class DocumentRepository:
    """PostgreSQL CRUD for document metadata and extracted text."""

    def __init__(self, connection_factory: Callable | None = None):
        self._connection_factory = connection_factory or connect

    def check_existence(self, file_id: UUID) -> bool:
        with self._connection_factory() as conn:
            row = conn.execute(
                "SELECT EXISTS (SELECT 1 FROM documents WHERE id = %s)",
                (file_id,),
            ).fetchone()
        return bool(row[0])

    def add(self, item: Document | DocumentContent) -> None:
        """Insert one row; a Document must exist before its content is inserted."""
        if isinstance(item, Document):
            try:
                with self._connection_factory() as conn:
                    self._insert_document(conn, item)
            except UniqueViolation as exc:
                raise DocumentConflictError(f"Document {item.id} already exists") from exc
            return

        if isinstance(item, DocumentContent):
            try:
                with self._connection_factory() as conn:
                    self._insert_content(conn, item)
            except UniqueViolation as exc:
                raise DocumentConflictError(
                    f"Content for document {item.id} already exists"
                ) from exc
            except ForeignKeyViolation as exc:
                raise DocumentNotFoundError(f"Document {item.id} not found") from exc
            return

        raise TypeError("Expected Document or DocumentContent")

    @staticmethod
    def _insert_document(conn, document: Document) -> None:
        conn.execute(
            """INSERT INTO documents (id, filename, status, uploaded_at, file_path)
               VALUES (%s, %s, %s, %s, %s)""",
            (document.id, document.filename, document.status.name,
             document.uploaded_at, document.file_path),
        )

    @staticmethod
    def _insert_content(conn, content: DocumentContent) -> None:
        conn.execute(
            """INSERT INTO document_contents
               (document_id, raw, pages, clean, page_count)
               VALUES (%s, %s, %s, %s, %s)""",
            (content.id, content.raw, content.pages, content.clean, content.page_count),
        )

    def save(self, document: Document, content: DocumentContent) -> None:
        """Insert metadata and content atomically; duplicate IDs are a conflict."""
        if document.id != content.id:
            raise ValueError("Document and content IDs must match")
        try:
            with self._connection_factory() as conn:
                self._insert_document(conn, document)
                self._insert_content(conn, content)
        except UniqueViolation as exc:
            raise DocumentConflictError(f"Document {document.id} already exists") from exc

    def update_status(self, file_id: UUID, status: Status) -> None:
        with self._connection_factory() as conn:
            result = conn.execute(
                "UPDATE documents SET status = %s WHERE id = %s",
                (status.name, file_id),
            )
            if result.rowcount == 0:
                raise DocumentNotFoundError(f"Document {file_id} not found")

    def update_content(self, content: DocumentContent) -> None:
        """Replace extracted content for an existing document."""
        with self._connection_factory() as conn:
            result = conn.execute(
                """UPDATE document_contents
                   SET raw = %s, pages = %s, clean = %s, page_count = %s
                   WHERE document_id = %s""",
                (content.raw, content.pages, content.clean, content.page_count, content.id),
            )
            if result.rowcount == 0:
                raise DocumentNotFoundError(f"Content for document {content.id} not found")

    def delete(self, file_id: UUID) -> str:
        """Delete metadata and cascade content; return the managed file path."""
        with self._connection_factory() as conn:
            row = conn.execute(
                "DELETE FROM documents WHERE id = %s RETURNING file_path", (file_id,)
            ).fetchone()
        if row is None:
            raise DocumentNotFoundError(f"Document {file_id} not found")
        return row[0]

    def get_document(self, file_id: UUID) -> Document:
        with self._connection_factory() as conn:
            row = conn.execute(
                """SELECT id, filename, status, uploaded_at, file_path
                   FROM documents WHERE id = %s""",
                (file_id,),
            ).fetchone()
        if row is None:
            raise DocumentNotFoundError(f"Document {file_id} not found")
        return self._document_from_row(row)

    @staticmethod
    def _document_from_row(row) -> Document:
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
                """SELECT c.raw, c.pages, c.clean, c.page_count, d.file_path
                   FROM document_contents AS c
                   JOIN documents AS d ON d.id = c.document_id
                   WHERE c.document_id = %s""",
                (file_id,),
            ).fetchone()
        if row is None:
            raise DocumentNotFoundError(f"Content for document {file_id} not found")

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
                   FROM documents ORDER BY uploaded_at, id"""
            ).fetchall()
        return {row[0]: self._document_from_row(row) for row in rows}

    def get_all_documents_content(self) -> dict[UUID, DocumentContent]:
        with self._connection_factory() as conn:
            rows = conn.execute(
                """SELECT c.document_id, c.raw, c.pages, c.clean, c.page_count, d.file_path
                   FROM document_contents AS c
                   JOIN documents AS d ON d.id = c.document_id
                   ORDER BY d.uploaded_at, d.id"""
            ).fetchall()
        return {
            row[0]: DocumentContent(
                id=row[0], raw=row[1], pages=list(row[2]), clean=row[3],
                page_count=row[4], file_path=row[5],
            )
            for row in rows
        }

    def list_documents(self) -> list[tuple]:
        query_path = Path(__file__).resolve().parents[3] / "database" / "queries" / "list_documents.sql"
        with self._connection_factory() as conn:
            return conn.execute(query_path.read_text(encoding="utf-8")).fetchall()
