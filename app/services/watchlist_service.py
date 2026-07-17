from __future__ import annotations

from typing import Dict

from ..database import Database


WATCH_STATES = [
    "New",
    "Reviewing",
    "Watching",
    "Pursue",
    "Teaming",
    "Preparing Response",
    "Submitted",
    "No Bid",
    "Lost",
    "Awarded",
    "Archived",
]


class WatchlistService:
    def __init__(self, db: Database):
        self.db = db

    def update(self, opportunity_id: int, values: Dict[str, str]) -> None:
        state = values.get("state", "New")
        if state not in WATCH_STATES:
            raise ValueError(f"Unsupported watchlist state: {state}")
        self.db.update_watchlist(opportunity_id, values)
