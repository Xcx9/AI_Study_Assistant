import pytest
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject


@pytest.fixture
def make_pdf(tmp_path):
    """Создаёт небольшой настоящий PDF; None означает пустую страницу."""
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
            # Hex encoding avoids PDF string escaping. Fixtures use ASCII text.
            encoded = text.encode("ascii").hex()
            stream.set_data(f"BT /F1 12 Tf 20 250 Td <{encoded}> Tj ET".encode())
            page[NameObject("/Contents")] = stream
        if password:
            writer.encrypt(password)
        path = tmp_path / name
        writer.write(path)
        return path
    return create
