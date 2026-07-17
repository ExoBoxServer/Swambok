from __future__ import annotations

from typing import Dict, List


PROMINENT_CHANGE_TYPES = {
    "new_opportunity",
    "amendment",
    "changed_response_deadline",
    "changed_set_aside",
    "changed_naics",
    "changed_notice_type",
    "changed_description",
    "new_resource_or_attachment",
    "status_change",
}


def summarize_changes(changes: List[Dict[str, str]]) -> str:
    if not changes:
        return "No material changes detected."
    labels = []
    for change in changes:
        label = change.get("summary") or change.get("change_type", "Change")
        if label not in labels:
            labels.append(label)
    return "; ".join(labels)
