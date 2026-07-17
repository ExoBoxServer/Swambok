from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from ..models import NormalizedOpportunity


@dataclass
class SourceFetchResult:
    source: str
    mode: str
    opportunities: list[NormalizedOpportunity] = field(default_factory=list)
    pages: int = 0
    partial: bool = False
    errors: list[str] = field(default_factory=list)


class OpportunitySource(ABC):
    name: str

    @abstractmethod
    def fetch(self, **filters) -> SourceFetchResult:
        raise NotImplementedError
