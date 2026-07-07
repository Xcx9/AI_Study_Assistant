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
    id: uuid
    filename: str
    status: Status
    uploaded_at: datetime
    page_count: int
    file_path: str




