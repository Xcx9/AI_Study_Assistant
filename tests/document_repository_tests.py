from dataclasses import replace
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.models.document import Document, DocumentContent, Status
from app.repository_errors import DocumentConflictError, DocumentNotFoundError


@pytest.fixture
def document():
    return Document(
        id=uuid4(),
        filename="lecture.pdf",
        status=Status.READY,
        uploaded_at=datetime.now(timezone.utc),
        file_path="/tmp/lecture.pdf",
    )


@pytest.fixture
def content(document):
    return DocumentContent(
        id=document.id,
        raw="Study text",
        pages=["Study text"],
        clean="Study text",
        page_count=1,
        file_path=document.file_path,
    )


def test_add_document_and_content_then_get(repository, document, content):
    repository.add(document)
    repository.add(content)

    assert repository.get_document(document.id) == document
    assert repository.get_document_content(document.id) == content


def test_content_requires_existing_document(repository, content):
    with pytest.raises(DocumentNotFoundError):
        repository.add(content)


def test_duplicate_document_is_a_conflict(repository, document):
    repository.add(document)
    with pytest.raises(DocumentConflictError):
        repository.add(document)


def test_duplicate_content_is_a_conflict(repository, document, content):
    repository.add(document)
    repository.add(content)
    with pytest.raises(DocumentConflictError):
        repository.add(content)


def test_invalid_object_is_rejected(repository):
    with pytest.raises(TypeError):
        repository.add("not a document")


@pytest.mark.parametrize("method_name", ["get_document", "get_document_content", "delete"])
def test_unknown_id_raises_not_found(repository, method_name):
    with pytest.raises(DocumentNotFoundError):
        getattr(repository, method_name)(uuid4())


def test_document_without_content_can_be_deleted(repository, document):
    repository.add(document)
    assert repository.delete(document.id) == document.file_path
    with pytest.raises(DocumentNotFoundError):
        repository.get_document(document.id)


def test_delete_cascades_to_content_and_keeps_other_document(repository, document, content):
    other = replace(document, id=uuid4(), filename="other.pdf", file_path="/tmp/other.pdf")
    repository.add(document)
    repository.add(content)
    repository.add(other)

    repository.delete(document.id)

    with pytest.raises(DocumentNotFoundError):
        repository.get_document_content(document.id)
    assert repository.get_document(other.id) == other


def test_list_documents_and_contents(repository, document, content):
    assert repository.get_all_documents() == {}
    assert repository.get_all_documents_content() == {}

    repository.save(document, content)

    assert repository.get_all_documents() == {document.id: document}
    assert repository.get_all_documents_content() == {document.id: content}
    assert repository.list_documents() == [(document.id, document.filename, "READY", 1)]


def test_save_rolls_back_document_if_content_is_invalid(repository, document, content):
    invalid_content = replace(content, page_count=2)

    with pytest.raises(Exception):
        repository.save(document, invalid_content)

    with pytest.raises(DocumentNotFoundError):
        repository.get_document(document.id)


def test_update_status_and_content(repository, document, content):
    repository.save(document, content)
    updated_content = replace(content, raw="Updated", pages=["Updated"], clean="Updated")

    repository.update_status(document.id, Status.PROCESSING)
    repository.update_content(updated_content)

    assert repository.get_document(document.id).status == Status.PROCESSING
    assert repository.get_document_content(document.id) == updated_content
