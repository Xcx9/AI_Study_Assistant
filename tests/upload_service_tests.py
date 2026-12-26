from pathlib import Path

import pytest

from app.models.document import DocumentContent, Status
from app.services.document_creator import DocumentCreator
from app.services.file_storage import FileStorage
from app.services.repositories.document_repository import DocumentRepository
from app.services.upload_service import UploadService


class FakeExtractionService:
    def __init__(self):
        self.calls = []

    def extract_text(self, file_id, file):
        self.calls.append((file_id, Path(file)))
        return DocumentContent(
            id=file_id,
            raw="Study text",
            pages=["Study text"],
            clean="Study text",
            page_count=1,
            file_path=str(file),
        )


class FailingExtractionService:
    def extract_text(self, file_id, file):
        raise ValueError("Cannot extract text")


@pytest.fixture
def extraction():
    return FakeExtractionService()


@pytest.fixture
def file_storage(tmp_path):
    return FileStorage(tmp_path / "uploads")


@pytest.fixture
def service(repository, extraction, file_storage):
    return UploadService(
        repository=repository,
        extraction=extraction,
        creator=DocumentCreator(),
        file_storage=file_storage,
    )


def test_upload_returns_ready(service, make_pdf):
    assert service.upload(make_pdf(["Lecture"], "lecture.pdf")) == Status.READY


def test_upload_saves_document_content_and_managed_file(service, repository, extraction, make_pdf, file_storage):
    source = make_pdf(["Lecture"], "lecture.pdf")
    service.upload(source)

    assert len(extraction.calls) == 1
    file_id, stored_path = extraction.calls[0]
    document = repository.get_document(file_id)
    content = repository.get_document_content(file_id)

    assert stored_path.parent == file_storage.storage_dir
    assert stored_path.is_file()
    assert document.id == content.id == file_id
    assert document.status == Status.READY
    assert document.filename == source.name
    assert document.file_path == content.file_path == str(stored_path)
    assert stored_path != source
    assert content.raw == "Study text"


def test_two_uploads_have_distinct_ids_and_files(service, repository, extraction, make_pdf):
    first_path = make_pdf(["First"], "first.pdf")
    second_path = make_pdf(["Second"], "second.pdf")
    service.upload(first_path)
    service.upload(second_path)

    first_id, first_file = extraction.calls[0]
    second_id, second_file = extraction.calls[1]
    assert first_id != second_id
    assert first_file != second_file
    assert first_file.is_file() and second_file.is_file()
    assert len(repository.get_all_documents()) == 2
    assert len(repository.get_all_documents_content()) == 2


def test_extraction_failure_leaves_no_row_or_managed_file(repository, file_storage, make_pdf):
    service = UploadService(
        repository=repository,
        extraction=FailingExtractionService(),
        creator=DocumentCreator(),
        file_storage=file_storage,
    )

    with pytest.raises(ValueError, match="Cannot extract text"):
        service.upload(make_pdf(["Broken"], "broken.pdf"))

    assert repository.get_all_documents() == {}
    assert repository.get_all_documents_content() == {}
    assert list(file_storage.storage_dir.iterdir()) == []


def test_separate_services_use_persistent_database(repository, test_connection_factory, file_storage, make_pdf):
    source = make_pdf(["Lecture"], "lecture.pdf")
    service = UploadService(
        repository=repository, extraction=FakeExtractionService(), file_storage=file_storage
    )
    service.upload(source)
    loaded_by_another_repository = DocumentRepository(test_connection_factory)

    assert len(loaded_by_another_repository.get_all_documents()) == 1


def test_real_pdf_upload_and_service_delete(repository, make_pdf, file_storage):
    service = UploadService(repository=repository, file_storage=file_storage)
    paths = [make_pdf(["First"], "first.pdf"), make_pdf(["Second", None], "second.pdf")]
    for path in paths:
        assert service.upload(path) == Status.READY

    documents = repository.get_all_documents().copy()
    assert len(documents) == 2
    for uid, document in documents.items():
        content = repository.get_document_content(uid)
        assert Path(document.file_path).is_file()
        assert content.file_path == document.file_path
        assert content.pages[0] in {"First", "Second"}
        service.delete(uid)
        assert not Path(document.file_path).exists()

    assert repository.get_all_documents() == {}
    assert repository.get_all_documents_content() == {}


def test_failed_upload_preserves_existing_rows(service, repository, extraction, make_pdf):
    service.upload(make_pdf(["Good"], "good.pdf"))
    uid = extraction.calls[0][0]
    before = repository.get_document(uid)

    service.extraction_manager = FailingExtractionService()
    with pytest.raises(ValueError, match="Cannot extract text"):
        service.upload(make_pdf(["Bad"], "bad.pdf"))

    assert repository.get_all_documents() == {uid: before}
    assert set(repository.get_all_documents_content()) == {uid}


def test_repeated_filename_does_not_overwrite(service, repository, make_pdf):
    source = make_pdf(["Same"], "same.pdf")
    service.upload(source)
    service.upload(source)

    docs = list(repository.get_all_documents().values())
    assert len(docs) == 2
    assert docs[0].filename == docs[1].filename == "same.pdf"
    assert docs[0].file_path != docs[1].file_path
    assert all(Path(document.file_path).is_file() for document in docs)
