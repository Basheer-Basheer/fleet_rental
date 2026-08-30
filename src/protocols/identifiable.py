from typing import Protocol
from uuid import UUID


class Identifiable(Protocol):
    id: UUID