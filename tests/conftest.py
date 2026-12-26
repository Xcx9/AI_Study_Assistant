import os
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from app.database_migrate import migrate


@pytest.fixture(scope="session")
def test_connection_factory():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.fail(
            "Set TEST_DATABASE_URL to a dedicated PostgreSQL database ending in _test",
            pytrace=False,
        )

    schema = f"test_{uuid4().hex}"
    with psycopg.connect(database_url, autocommit=True) as conn:
        if not conn.info.dbname.endswith("_test"):
            pytest.fail("TEST_DATABASE_URL must target a database whose name ends in _test", pytrace=False)
        conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))

    def connect_test_schema():
        conn = psycopg.connect(database_url)
        conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
        return conn

    try:
        migrate(connect_test_schema)
        yield connect_test_schema
    finally:
        with psycopg.connect(database_url, autocommit=True) as conn:
            conn.execute(sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(schema)))


@pytest.fixture
def repository(test_connection_factory):
    with test_connection_factory() as conn:
        conn.execute("TRUNCATE TABLE documents CASCADE")

    from app.services.repositories.document_repository import DocumentRepository
    return DocumentRepository(test_connection_factory)


@pytest.fixture
def make_pdf(tmp_path):
    """Create a small PDF; None represents a blank page."""
    def create(pages, name="sample.pdf", password=None):
        writer = PdfWriter()
        for text in pages:
            page = writer.add_blank_page(width=300, height=300)
            if text is None:
                continue
            font = DictionaryObject({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            })
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})
            })
            stream = DecodedStreamObject()
            encoded = text.encode("ascii").hex()
            stream.set_data(f"BT /F1 12 Tf 20 250 Td <{encoded}> Tj ET".encode())
            page[NameObject("/Contents")] = stream
        if password:
            writer.encrypt(password)
        path = tmp_path / name
        writer.write(path)
        return path
    return create
