from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import uuid

class Status(Enum):
    READY = 1
    PROCESSING = 2
    FAILED = 3
    CANCELLED = 4

@dataclass
class Document:
    """
    :arg\n
    id: uuid\n
    filename: str\n
    status: Status()\n
    uploaded_at: datetime\n
    file_path: str
    """
    id: uuid
    filename: str
    status: Status
    uploaded_at: datetime
    file_path: str

@dataclass
class DocumentContent:
    """
        :arg\n
        id: uuid\n
        raw: str\n
        pages: list\n
        clean: str\n
        page_count: int\n
        file_path: str
        """
    id: uuid
    raw: str
    pages: list
    clean: str
    page_count: int
    file_path: str
