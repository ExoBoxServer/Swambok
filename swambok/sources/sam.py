from __future__ import annotations

import logging
import time
from datetime import date, timedelta
from typing import Any

import requests

from ..models import NormalizedOpportunity, OpportunityKind
from .base import OpportunitySource, SourceFetchResult

log = logging.getLogger(__name__)


class SamGovSource(OpportunitySource):
    name = "sam.gov"

    def __init__(self, api_key: str, endpoint: str, timeout: tuple[int, int] = (10, 45), retries: int = 2):
        self.api_key = api_key
        self.endpoint = endpoint
        self.timeout = timeout
        self.retries = max(0, min(retries, 3))
        self.session = requests.Session()

    def fetch(self, **filters) -> SourceFetchResult:
        if not self.api_key:
            return SourceFetchResult(source=self.name, mode="live", partial=True, errors=["SAM_API_KEY is not configured."])
        days_back = max(1, min(int(filters.get("days_back", 30)), 365))
        page_size = max(1, min(int(filters.get("page_size", 100)), 1000))
        max_pages = max(1, min(int(filters.get("max_pages", 5)), 20))
        posted_to = date.today()
        posted_from = posted_to - timedelta(days=days_back)
        base_params: dict[str, Any] = {
            "api_key": self.api_key,
            "limit": page_size,
            "postedFrom": posted_from.strftime("%m/%d/%Y"),
            "postedTo": posted_to.strftime("%m/%d/%Y"),
            "active": "true",
        }
        if filters.get("naics"):
            base_params["naicsCode"] = str(filters["naics"])
        if filters.get("keyword"):
            base_params["title"] = str(filters["keyword"])

        result = SourceFetchResult(source=self.name, mode="live")
        for page in range(max_pages):
            params = {**base_params, "offset": page * page_size}
            try:
                payload = self._get_json(params)
            except Exception as exc:
                result.partial = bool(result.opportunities)
                result.errors.append(f"SAM page {page + 1} failed: {type(exc).__name__}: {exc}")
                break
            records = payload.get("opportunitiesData") or []
            if not isinstance(records, list):
                result.errors.append("SAM response opportunitiesData was not a list.")
                result.partial = True
                break
            for record in records:
                result.opportunities.append(self.normalize(record))
            result.pages += 1
            total = int(payload.get("totalRecords") or len(result.opportunities))
            if not records or len(result.opportunities) >= total or len(records) < page_size:
                break
        return result

    def _get_json(self, params: dict[str, Any]) -> dict[str, Any]:
        for attempt in range(self.retries + 1):
            try:
                response = self.session.get(self.endpoint, params=params, timeout=self.timeout)
            except (requests.Timeout, requests.ConnectionError):
                if attempt >= self.retries:
                    raise
                time.sleep(1.5 * (attempt + 1))
                continue
            if response.status_code == 429 and attempt < self.retries:
                retry_after = response.headers.get("Retry-After", "1")
                try:
                    delay = min(30.0, max(0.5, float(retry_after)))
                except ValueError:
                    delay = 1.5 * (attempt + 1)
                time.sleep(delay)
                continue
            if response.status_code >= 500 and attempt < self.retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError("SAM response was not a JSON object")
            return payload
        raise RuntimeError("SAM retry budget exhausted")

    @staticmethod
    def normalize(record: dict[str, Any]) -> NormalizedOpportunity:
        notice_id = str(record.get("noticeId") or record.get("noticeID") or "").strip()
        data = record.get("data") if isinstance(record.get("data"), dict) else {}
        place = data.get("placeOfPerformance") if isinstance(data.get("placeOfPerformance"), dict) else {}
        state = place.get("state") if isinstance(place.get("state"), dict) else {}
        contacts = data.get("pointOfContact") if isinstance(data.get("pointOfContact"), list) else []
        resources = record.get("resourceLinks") if isinstance(record.get("resourceLinks"), list) else []
        return NormalizedOpportunity(
            id=f"sam-{notice_id}",
            source="sam.gov",
            source_id=notice_id,
            kind=OpportunityKind.CONTRACT,
            title=str(record.get("title") or "Untitled contract opportunity"),
            agency=str(record.get("fullParentPathName") or record.get("department") or "Federal agency"),
            office=str(record.get("office") or ""),
            solicitation_number=str(record.get("solicitationNumber") or ""),
            opportunity_type=str(record.get("type") or record.get("baseType") or ""),
            status="active" if str(record.get("active", "Yes")).lower() in {"yes", "true", "active"} else "inactive",
            posted_date=str(record.get("postedDate") or ""),
            close_date=str(record.get("responseDeadLine") or record.get("reponseDeadLine") or ""),
            description=str(record.get("description") or record.get("title") or ""),
            source_url=str(record.get("uiLink") or ""),
            naics=[str(record.get("naicsCode"))] if record.get("naicsCode") else [],
            psc=[str(record.get("classificationCode"))] if record.get("classificationCode") else [],
            set_aside=str(record.get("setAside") or record.get("setAsideCode") or ""),
            location=str(state.get("name") or state.get("code") or place.get("city") or ""),
            contacts=contacts,
            attachments=[{"url": str(url), "name": "SAM resource"} for url in resources],
            source_specific=record,
            fixture_backed=False,
            freshness="Live SAM.gov response",
        )
