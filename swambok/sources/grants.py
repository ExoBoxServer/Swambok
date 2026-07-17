from __future__ import annotations

import time
from typing import Any

import requests

from ..models import NormalizedOpportunity, OpportunityKind
from .base import OpportunitySource, SourceFetchResult


class GrantsGovSource(OpportunitySource):
    name = "simpler.grants.gov"

    def __init__(self, api_key: str, endpoint: str, timeout: tuple[int, int] = (10, 45), retries: int = 2):
        self.api_key = api_key
        self.endpoint = endpoint
        self.timeout = timeout
        self.retries = max(0, min(retries, 3))
        self.session = requests.Session()

    def fetch(self, **filters) -> SourceFetchResult:
        if not self.api_key:
            return SourceFetchResult(source=self.name, mode="live", partial=True, errors=["GRANTS_API_KEY is not configured."])
        page_size = max(1, min(int(filters.get("page_size", 50)), 500))
        max_pages = max(1, min(int(filters.get("max_pages", 5)), 20))
        result = SourceFetchResult(source=self.name, mode="live")
        for page in range(1, max_pages + 1):
            body: dict[str, Any] = {
                "pagination": {
                    "page_offset": page,
                    "page_size": page_size,
                    "sort_order": [{"order_by": "post_date", "sort_direction": "descending"}],
                },
                "filters": {"opportunity_status": {"one_of": ["posted", "forecasted"]}},
            }
            if filters.get("keyword"):
                body["query"] = str(filters["keyword"])[:100]
            try:
                payload = self._post_json(body)
            except Exception as exc:
                result.partial = bool(result.opportunities)
                result.errors.append(f"Grants page {page} failed: {type(exc).__name__}: {exc}")
                break
            records = payload.get("data") or []
            if not isinstance(records, list):
                result.partial = True
                result.errors.append("Grants response data was not a list.")
                break
            result.opportunities.extend(self.normalize(record) for record in records)
            result.pages += 1
            pagination = payload.get("pagination_info") or {}
            total_pages = int(pagination.get("total_pages") or page)
            if not records or page >= total_pages or len(records) < page_size:
                break
        return result

    def _post_json(self, body: dict[str, Any]) -> dict[str, Any]:
        headers = {"X-API-Key": self.api_key, "Content-Type": "application/json"}
        for attempt in range(self.retries + 1):
            try:
                response = self.session.post(self.endpoint, headers=headers, json=body, timeout=self.timeout)
            except (requests.Timeout, requests.ConnectionError):
                if attempt >= self.retries:
                    raise
                time.sleep(1.5 * (attempt + 1))
                continue
            if response.status_code == 429 and attempt < self.retries:
                try:
                    delay = min(30.0, max(0.5, float(response.headers.get("Retry-After", "1"))))
                except ValueError:
                    delay = 1.5
                time.sleep(delay)
                continue
            if response.status_code >= 500 and attempt < self.retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError("Grants response was not a JSON object")
            return payload
        raise RuntimeError("Grants retry budget exhausted")

    @staticmethod
    def normalize(record: dict[str, Any]) -> NormalizedOpportunity:
        summary = record.get("summary") if isinstance(record.get("summary"), dict) else {}
        opportunity_id = str(record.get("opportunity_id") or record.get("legacy_opportunity_id") or "")

        def descriptions(value: Any) -> list[str]:
            if not isinstance(value, list):
                return []
            return [str(item.get("description") or item.get("name") or item) for item in value]

        return NormalizedOpportunity(
            id=f"grant-{opportunity_id}",
            source="simpler.grants.gov",
            source_id=opportunity_id,
            kind=OpportunityKind.GRANT,
            title=str(record.get("opportunity_title") or "Untitled grant opportunity"),
            agency=str(record.get("agency_name") or record.get("top_level_agency_name") or "Federal agency"),
            solicitation_number=str(record.get("opportunity_number") or ""),
            opportunity_type=str(record.get("category") or "grant"),
            status=str(record.get("opportunity_status") or "posted"),
            posted_date=str(summary.get("post_date") or record.get("created_at") or ""),
            close_date=str(summary.get("close_date") or ""),
            description=str(summary.get("summary_description") or summary.get("additional_info") or record.get("opportunity_title") or ""),
            source_url=f"https://simpler.grants.gov/opportunity/{opportunity_id}",
            eligibility=descriptions(summary.get("applicant_types")),
            award_floor=summary.get("award_floor"),
            award_ceiling=summary.get("award_ceiling"),
            estimated_funding=summary.get("estimated_total_program_funding"),
            expected_awards=summary.get("expected_number_of_awards"),
            funding_instrument=", ".join(descriptions(summary.get("funding_instruments"))),
            funding_category=str(record.get("category") or ""),
            cost_sharing=summary.get("is_cost_sharing"),
            source_specific=record,
            fixture_backed=False,
            freshness="Live Simpler.Grants.gov response",
        )
