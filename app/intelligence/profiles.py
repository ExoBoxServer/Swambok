from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Any, Dict, List


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


class ProfileStore:
    def __init__(self, config_dir: Path):
        self.config_dir = Path(config_dir)
        self.capabilities = load_json(self.config_dir / "ctg_capabilities.json")
        self.naics_profiles = load_json(self.config_dir / "naics_profiles.json")
        self.scoring_policy = load_json(self.config_dir / "scoring_policy.json")
        self.alignment_model = load_json(self.config_dir / "ctg_alignment_model.json")
        self.alignment_rule_hash = hashlib.sha256(
            json.dumps(self.alignment_model, ensure_ascii=True, sort_keys=True).encode("utf-8")
        ).hexdigest()[:16]

    def naics_codes(self) -> List[str]:
        return [profile["code"] for profile in self.naics_profiles["profiles"]]

    def profile_for_naics(self, code: str) -> Dict[str, Any]:
        for profile in self.naics_profiles["profiles"]:
            if str(profile.get("code")) == str(code):
                return profile
        return {}

    def lane(self, lane_id: str) -> Dict[str, Any]:
        for lane in self.capabilities["lanes"]:
            if lane["id"] == lane_id:
                return lane
        return {}

    def all_positive_terms(self) -> List[str]:
        terms: List[str] = []
        for lane in self.capabilities["lanes"]:
            terms.extend(lane.get("positive_terms", []))
        for profile in self.naics_profiles["profiles"]:
            terms.extend(profile.get("positive_terms", []))
        return sorted(set(term.lower() for term in terms))

    def all_negative_terms(self) -> List[str]:
        terms: List[str] = []
        for profile in self.naics_profiles["profiles"]:
            terms.extend(profile.get("negative_terms", []))
        terms.extend(self.scoring_policy.get("soft_negative_terms", []))
        return sorted(set(term.lower() for term in terms))
