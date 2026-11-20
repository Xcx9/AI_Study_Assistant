from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.models.document import Document, DocumentContent, Status
from app.services.repositories.document_repository import DocumentRepository


@pytest.fixture
def repository():
    return DocumentRepository()


@pytest.fixture
def document():
    return Document(
        id=uuid4(),
        filename="lecture.pdf",
        status=Status.READY,
        uploaded_at=datetime.now(timezone.utc),
        file_path="lecture.pdf",
    )


@pytest.fixture
def content(document):
    return DocumentContent(
        id=document.id,
        raw="Учебный текст",
        pages=["Учебный текст"],
        clean="Учебный текст",
        page_count=1,
        file_path=document.file_path,
    )


@pytest.mark.parametrize("content_first", [False, True])
def test_add_and_get(repository, document, content, content_first):
    objects = [content, document] if content_first else [document, content]

    for obj in objects:
        repository.add(obj)

    assert repository.get_document(document.id) == document
    assert repository.get_document_content(document.id) == content


def test_duplicate_document_is_rejected(repository, document):
    repository.add(document)

    with pytest.raises(ValueError):
        repository.add(document)


def test_duplicate_content_is_rejected(repository, content):
    repository.add(content)

    with pytest.raises(ValueError):
        repository.add(content)


def test_invalid_object_is_rejected(repository):
    with pytest.raises(TypeError):
        repository.add("Это не документ")


@pytest.mark.parametrize(
    "method_name",
    ["get_document", "get_document_content", "delete"],
)
def test_unknown_id_raises_error(repository, method_name):
    method = getattr(repository, method_name)

    with pytest.raises(KeyError):
        method(uuid4())


def test_document_without_content(repository, document):
    repository.add(document)

    with pytest.raises(KeyError):
        repository.get_document_content(document.id)

    # Отсутствие содержимого не должно мешать удалению.
    repository.delete(document.id)

    with pytest.raises(KeyError):
        repository.get_document(document.id)


def test_delete_removes_document_and_content(repository, document, content):
    repository.add(document)
    repository.add(content)

    repository.delete(document.id)

    with pytest.raises(KeyError):
        repository.get_document(document.id)

    with pytest.raises(KeyError):
        repository.get_document_content(document.id)


def test_delete_keeps_other_document(repository, document, content):
    other = Document(
        id=uuid4(),
        filename="other.pdf",
        status=Status.READY,
        uploaded_at=datetime.now(timezone.utc),
        file_path="other.pdf",
    )
    repository.add(document)
    repository.add(content)
    repository.add(other)

    repository.delete(document.id)

    assert repository.get_document(other.id) == other


def test_list_documents_and_contents(repository, document, content):
    assert repository.get_all_documents() == {}
    assert repository.get_all_documents_content() == {}

    repository.add(document)
    repository.add(content)

    assert repository.get_all_documents() == {document.id: document}
    assert repository.get_all_documents_content() == {document.id: content}


def test_content_can_be_read_without_metadata(repository, content):
    repository.add(content)
    assert repository.get_document_content(content.id) == content


def test_duplicate_does_not_replace_original(repository, document, content):
    from dataclasses import replace
    repository.add(document)
    repository.add(content)
    with pytest.raises(ValueError):
        repository.add(replace(document, filename="replacement.pdf"))
    with pytest.raises(ValueError):
        repository.add(replace(content, clean="replacement"))
    assert repository.get_document(document.id) == document
    assert repository.get_document_content(document.id) == content
