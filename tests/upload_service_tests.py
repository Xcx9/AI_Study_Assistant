import pytest

from app.models.document import DocumentContent, Status
from app.services.document_creator import DocumentCreator
from app.services.repositories.document_repository import DocumentRepository
from app.services.upload_service import UploadService


class FakeExtractionService:
    def __init__(self):
        self.calls = []

    def extract_text(self, file_id, file):
        # Запоминаем, с какими аргументами вызвали извлечение.
        self.calls.append((file_id, file))

        return DocumentContent(
            id=file_id,
            raw="Учебный текст",
            pages=["Учебный текст"],
            clean="Учебный текст",
            page_count=1,
            file_path=str(file),
        )


class FailingExtractionService:
    def extract_text(self, file_id, file):
        raise ValueError("Cannot extract text")


@pytest.fixture
def repository():
    return DocumentRepository()


@pytest.fixture
def extraction():
    return FakeExtractionService()


@pytest.fixture
def service(repository, extraction):
    return UploadService(
        repository=repository,
        extraction=extraction,
        creator=DocumentCreator(),
    )


def test_upload_returns_ready(service):
    status = service.upload("lecture.pdf")

    assert status == Status.READY


def test_upload_saves_document_and_content(service, repository, extraction):
    service.upload("lecture.pdf")

    assert len(extraction.calls) == 1
    file_id, file = extraction.calls[0]

    document = repository.get_document(file_id)
    content = repository.get_document_content(file_id)

    assert file == "lecture.pdf"
    assert document.id == content.id == file_id
    assert document.status == Status.READY
    assert document.filename == "lecture.pdf"
    assert document.file_path == content.file_path == "lecture.pdf"
    assert content.raw == "Учебный текст"
    assert content.pages == ["Учебный текст"]


def test_two_uploads_have_distinct_ids(service, repository, extraction):
    service.upload("first.pdf")
    service.upload("second.pdf")

    assert len(extraction.calls) == 2
    first_id, first_file = extraction.calls[0]
    second_id, second_file = extraction.calls[1]

    assert first_id != second_id
    assert first_file == "first.pdf"
    assert second_file == "second.pdf"

    assert len(repository.get_all_documents()) == 2
    assert len(repository.get_all_documents_content()) == 2

    # Проверяем обе пары, чтобы заметить перезапись первого документа.
    for file_id, file in extraction.calls:
        document = repository.get_document(file_id)
        content = repository.get_document_content(file_id)

        assert document.file_path == file
        assert content.file_path == file
        assert document.id == content.id


def test_extraction_failure_leaves_repository_empty(repository):
    service = UploadService(
        repository=repository,
        extraction=FailingExtractionService(),
        creator=DocumentCreator(),
    )

    with pytest.raises(ValueError, match="Cannot extract text"):
        service.upload("broken.pdf")

    assert repository.get_all_documents() == {}
    assert repository.get_all_documents_content() == {}


def test_default_services_have_independent_storage():
    first = UploadService(extraction=FakeExtractionService())
    second = UploadService(extraction=FakeExtractionService())
    first.upload("first.pdf")
    assert second.storage_manager.get_all_documents() == {}
    assert second.storage_manager.get_all_documents_content() == {}


def test_real_pdf_upload_and_delete(make_pdf, repository):
    service = UploadService(repository=repository)
    for path in [make_pdf(["First"], "first.pdf"),
                 make_pdf(["Second", None], "second.pdf")]:
        assert service.upload(str(path)) == Status.READY
    documents = repository.get_all_documents().copy()
    assert len(documents) == 2
    assert len(repository.get_all_documents_content()) == 2
    for uid, document in documents.items():
        content = repository.get_document_content(uid)
        assert content.file_path == document.file_path
        assert content.pages[0] in {"First", "Second"}
        service.storage_manager.delete(uid)
    assert repository.get_all_documents() == {}
    assert repository.get_all_documents_content() == {}


def test_failure_preserves_existing_document(service, repository, extraction):
    service.upload("good.pdf")
    uid = extraction.calls[0][0]
    before = repository.get_document(uid)
    service.extraction_manager = FailingExtractionService()
    with pytest.raises(ValueError, match="Cannot extract text"):
        service.upload("bad.pdf")
    assert repository.get_all_documents() == {uid: before}
    assert set(repository.get_all_documents_content()) == {uid}
    service.extraction_manager = extraction
    assert service.upload("next.pdf") == Status.READY
    assert len(repository.get_all_documents()) == 2


def test_repeated_filename_does_not_overwrite(service, repository):
    service.upload("same.pdf")
    service.upload("same.pdf")
    assert len(repository.get_all_documents()) == 2
    assert len(repository.get_all_documents_content()) == 2
