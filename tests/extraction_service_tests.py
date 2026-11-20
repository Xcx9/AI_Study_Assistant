from types import SimpleNamespace
from uuid import uuid4

import pytest
from pypdf.errors import PdfReadError, FileNotDecryptedError
from app.services.extraction_service import ExtractionService


def test_real_pdf_page_order_and_identity(make_pdf):
    path = make_pdf(["First page", None, "Last page"])
    uid = uuid4()
    content = ExtractionService().extract_text(uid, path)
    assert content.id == uid
    assert content.file_path == str(path)
    assert content.pages == ["First page", "", "Last page"]
    assert content.page_count == 3
    assert content.raw == "First page\n\n\n\nLast page"
    assert content.clean == "First page\n\nLast page"


def test_blank_pdf(make_pdf):
    content = ExtractionService().extract_text(uuid4(), make_pdf([None]))
    assert content.pages == [""]
    assert content.page_count == 1
    assert content.raw == content.clean == ""


def test_cleanup_preserves_original_text(monkeypatch):
    original = "  Привет   мир  \n\n\n  Второй\tабзац  \n"
    reader = SimpleNamespace(pages=[
        SimpleNamespace(extract_text=lambda: original),
        SimpleNamespace(extract_text=lambda: None),
    ])
    monkeypatch.setattr("app.services.extraction_service.PdfReader", lambda _: reader)
    content = ExtractionService().extract_text(uuid4(), "fake.pdf")
    assert content.pages == [original, ""]
    assert content.raw == original + "\n\n"
    assert content.clean == "Привет мир\n\nВторой абзац"
    assert content.page_count == 2


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        ExtractionService().extract_text(uuid4(), tmp_path / "missing.pdf")


def test_corrupt_pdf(tmp_path):
    path = tmp_path / "broken.pdf"
    path.write_bytes(b"not a PDF")
    with pytest.raises(PdfReadError):
        ExtractionService().extract_text(uuid4(), path)


def test_password_protected_pdf(make_pdf):
    path = make_pdf(["Private"], password="test-password")
    with pytest.raises(FileNotDecryptedError):
        ExtractionService().extract_text(uuid4(), path)
