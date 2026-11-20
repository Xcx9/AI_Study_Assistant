from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from uuid import UUID

class Status(Enum):
    READY = 1
    PROCESSING = 2
    FAILED = 3
    CANCELLED = 4

@dataclass
class Document:
    """
    :arg\n
    id: UUID\n
    filename: str\n
    status: Status()\n
    uploaded_at: datetime\n
    file_path: str
    """
    id: UUID
    filename: str
    status: Status
    uploaded_at: datetime
    file_path: str

@dataclass
class DocumentContent:
    """
        :arg\n
        id: UUID\n
        raw: str\n
        pages: list[str]\n
        clean: str\n
        page_count: int\n
        file_path: str
        """
    id: UUID
    raw: str
    pages: list[str]
    clean: str
    page_count: int
    file_path: str
