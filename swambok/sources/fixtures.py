from __future__ import annotations

import json
from pathlib import Path

from ..models import NormalizedOpportunity
from .base import OpportunitySource, SourceFetchResult


class FixtureOpportunitySource(OpportunitySource):
    name = "fixtures"

    def __init__(self, path: Path):
        self.path = Path(path)

    def fetch(self, **filters) -> SourceFetchResult:
        records = json.loads(self.path.read_text(encoding="utf-8"))
        kind = str(filters.get("kind", "")).lower()
        keyword = str(filters.get("keyword", "")).lower()
        opportunities = [NormalizedOpportunity.model_validate(item) for item in records]
        if kind:
            opportunities = [item for item in opportunities if item.kind.value == kind]
        if keyword:
            opportunities = [
                item for item in opportunities if keyword in f"{item.title} {item.description} {item.agency}".lower()
            ]
        return SourceFetchResult(source=self.name, mode="fixture", opportunities=opportunities, pages=1)
