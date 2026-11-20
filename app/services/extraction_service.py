from pypdf import PdfReader
from app.services.document_creator import DocumentCreator

class ExtractionService:
    def __init__(self):
        self.document_creator = DocumentCreator()

    def extract_text(self, file_id, file):
        reader = PdfReader(file)
        number_of_pages = len(reader.pages)
        pages = [
            page.extract_text() or ""
            for page in reader.pages
        ]
        raw = "\n\n".join(pages)

        clean_lines = []

        for line in raw.splitlines():
            cleaned_line = " ".join(line.split())

            if cleaned_line:
                clean_lines.append(cleaned_line)
            elif clean_lines and clean_lines[-1] != "":
                clean_lines.append("")

        clean = "\n".join(clean_lines).strip()
        return self.document_creator.create_document_content(
            file_id=file_id,
            raw=raw,
            pages=pages,
            clean=clean,
            page_count=len(pages),
            file_path=str(file),
        )
