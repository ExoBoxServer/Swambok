from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable

from .models import CapabilityConcept


def normalize_capability_text(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


class CapabilityOntology:
    """Curated exact-alias resolver that never claims unsupported equivalence."""

    def __init__(self, concepts: Iterable[CapabilityConcept]):
        self.concepts = list(concepts)
        self.by_id = {item.id: item for item in self.concepts}
        self.alias_index: dict[str, CapabilityConcept] = {}
        for concept in self.concepts:
            for label in [concept.canonical_name, *concept.aliases]:
                self.alias_index[normalize_capability_text(label)] = concept

    @classmethod
    def from_path(cls, path: Path) -> "CapabilityOntology":
        payload = json.loads(path.read_text(encoding="utf-8"))
        return cls(CapabilityConcept.model_validate(item) for item in payload)

    def resolve(self, original_text: str) -> CapabilityConcept | None:
        return self.alias_index.get(normalize_capability_text(original_text))

    def canonical_name(self, original_text: str) -> str:
        concept = self.resolve(original_text)
        return concept.canonical_name if concept else original_text.strip()

    def seed(self, db) -> None:
        from .db import json_text, utc_now

        now = utc_now()
        with db.connect() as conn:
            for concept in self.concepts:
                conn.execute(
                    """INSERT INTO capability_concepts(id,canonical_name,category,description,parent_id,related_technologies_json,naics_json,psc_json,created_at,updated_at)
                       VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET canonical_name=excluded.canonical_name,
                       category=excluded.category,description=excluded.description,parent_id=excluded.parent_id,
                       related_technologies_json=excluded.related_technologies_json,naics_json=excluded.naics_json,
                       psc_json=excluded.psc_json,updated_at=excluded.updated_at""",
                    (concept.id, concept.canonical_name, concept.category, concept.description, concept.parent_id,
                     json_text(concept.related_technologies), json_text(concept.naics), json_text(concept.psc), now, now),
                )
                for alias in concept.aliases:
                    conn.execute(
                        "INSERT INTO capability_aliases(alias,capability_id,equivalence,source) VALUES(?,?,\'alias\',\'curated\') ON CONFLICT(alias) DO UPDATE SET capability_id=excluded.capability_id",
                        (alias, concept.id),
                    )
