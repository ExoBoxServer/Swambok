from __future__ import annotations

import json
import logging
import socket
import ssl
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import requests

from ..config import Settings
from ..models import QueryFetchResult

log = logging.getLogger(__name__)

OFFICIAL_PRODUCTION_ENDPOINT = "https://api.sam.gov/opportunities/v2/search"
LEGACY_PROD_ENDPOINT = "https://api.sam.gov/prod/opportunities/v2/search"
DEFAULT_PROVEN_ENDPOINT = LEGACY_PROD_ENDPOINT

DIAG_OK = 0
DIAG_CONFIG = 1
DIAG_AUTH = 2
DIAG_ENDPOINT = 3
DIAG_QUERY = 4
DIAG_SERVICE = 5
DIAG_NETWORK = 6


class SamError(Exception):
    exit_code = DIAG_SERVICE


class SamConfigurationError(SamError):
    exit_code = DIAG_CONFIG


class SamAuthenticationError(SamError):
    exit_code = DIAG_AUTH


class SamEndpointError(SamError):
    exit_code = DIAG_ENDPOINT


class SamQueryError(SamError):
    exit_code = DIAG_QUERY


class SamRateLimitError(SamError):
    exit_code = DIAG_SERVICE


class SamServiceError(SamError):
    exit_code = DIAG_SERVICE


class SamNetworkError(SamError):
    exit_code = DIAG_NETWORK


@dataclass
class SamRequestSummary:
    endpoint: str
    params: Dict[str, Any]
    api_key_present: bool
    api_key_status: str


@dataclass
class SamResponseSummary:
    status_code: Optional[int] = None
    content_type: str = ""
    body_length: int = 0
    elapsed_seconds: float = 0.0
    json_present: bool = False
    json_keys: List[str] = field(default_factory=list)
    total_records: Optional[int] = None
    record_count: Optional[int] = None
    error_message: str = ""
    classification: str = "not_run"
    retry_after: str = ""


@dataclass
class SamEndpointDiagnostic:
    endpoint: str
    request: SamRequestSummary
    dns_ok: bool = False
    dns_addresses: List[str] = field(default_factory=list)
    tls_ok: bool = False
    tls_version: str = ""
    tls_error: str = ""
    network_error: str = ""
    response: SamResponseSummary = field(default_factory=SamResponseSummary)


def _date(value: datetime) -> str:
    return value.strftime("%m/%d/%Y")


def _safe_params(params: Dict[str, Any]) -> Dict[str, Any]:
    safe = dict(params)
    if "api_key" in safe:
        safe["api_key"] = "***MASKED***"
    return safe


def _body_preview(response: requests.Response, max_chars: int = 500) -> str:
    text = response.text or ""
    if "api_key=" in text:
        text = text.replace("api_key=", "api_key=***MASKED***")
    return text[:max_chars]


def _parse_json(response: requests.Response) -> tuple[Optional[Dict[str, Any]], str]:
    if not response.content:
        return None, ""
    try:
        payload = response.json()
    except ValueError as exc:
        return None, f"Invalid JSON response: {exc}"
    if not isinstance(payload, dict):
        return None, "JSON response was not an object."
    return payload, ""


def _extract_error(payload: Optional[Dict[str, Any]]) -> str:
    if not payload:
        return ""
    for key in ("message", "error", "errorMessage", "errors"):
        if key in payload:
            return str(payload[key])
    return ""


def classify_response(response: requests.Response) -> SamResponseSummary:
    elapsed = response.elapsed.total_seconds() if getattr(response, "elapsed", None) else 0.0
    body = response.content or b""
    content_type = response.headers.get("Content-Type", response.headers.get("content-type", ""))
    payload, json_error = _parse_json(response)
    error_message = _extract_error(payload) or json_error
    total_records = payload.get("totalRecords") if payload else None
    records = payload.get("opportunitiesData") if payload else None
    record_count = len(records) if isinstance(records, list) else None
    classification = "unknown"

    if response.status_code == 200:
        if payload is None:
            classification = "malformed_json"
            error_message = error_message or "SAM returned HTTP 200 but the body was not valid JSON."
        elif isinstance(records, list):
            classification = "ok_records" if records else "ok_no_records"
        else:
            classification = "malformed_schema"
            error_message = "SAM JSON did not include opportunitiesData as a list."
    elif response.status_code == 400:
        classification = "query_error"
        error_message = error_message or "SAM rejected the query parameters."
    elif response.status_code == 401:
        classification = "authentication_error"
        error_message = error_message or "SAM authentication failed. Regenerate or verify the public API key."
    elif response.status_code == 403:
        classification = "authorization_error"
        error_message = error_message or "SAM rejected access for this key or account."
    elif response.status_code == 404:
        if payload is not None:
            classification = "structured_no_data_or_not_found"
            error_message = error_message or "SAM returned a structured 404 response."
        elif len(body) == 0:
            classification = "blank_gateway_404"
            error_message = "SAM endpoint returned a gateway-level 404 with an empty body. The configured route may be invalid, unavailable, or blocked before the API application handled the request."
        else:
            classification = "unstructured_404"
            error_message = "SAM returned HTTP 404 without a recognized JSON error body."
    elif response.status_code == 429:
        classification = "rate_limited"
        error_message = error_message or "SAM rate limit was reached."
    elif response.status_code >= 500:
        classification = "service_error"
        error_message = error_message or f"SAM service returned HTTP {response.status_code}."
    else:
        classification = "unexpected_status"
        error_message = error_message or f"SAM returned HTTP {response.status_code}."

    return SamResponseSummary(
        status_code=response.status_code,
        content_type=content_type,
        body_length=len(body),
        elapsed_seconds=round(elapsed, 3),
        json_present=payload is not None,
        json_keys=sorted(payload.keys()) if payload else [],
        total_records=total_records if isinstance(total_records, int) else None,
        record_count=record_count,
        error_message=error_message,
        classification=classification,
        retry_after=response.headers.get("Retry-After", ""),
    )


def response_to_exception(summary: SamResponseSummary) -> SamError:
    message = summary.error_message or f"SAM returned HTTP {summary.status_code}."
    if summary.classification in {"authentication_error", "authorization_error"}:
        return SamAuthenticationError(message)
    if summary.classification in {"blank_gateway_404", "unstructured_404"}:
        return SamEndpointError(message)
    if summary.classification in {"query_error", "malformed_schema", "malformed_json"}:
        return SamQueryError(message)
    if summary.classification == "rate_limited":
        return SamRateLimitError(message)
    if summary.classification == "service_error":
        return SamServiceError(message)
    return SamServiceError(message)


class SamGovClient:
    def __init__(self, settings: Settings, session: Optional[requests.Session] = None):
        self.settings = settings
        self.session = session

    def build_search_params(
        self,
        *,
        posted_from: datetime,
        posted_to: datetime,
        limit: int = 1,
        offset: int = 0,
        naics: str = "",
    ) -> Dict[str, Any]:
        if not self.settings.sam_api_key:
            raise SamConfigurationError("SAM_API_KEY is not configured.")
        if not self.settings.sam_api_base_url:
            raise SamConfigurationError("SAM_API_BASE_URL is not configured.")
        if limit < 1 or limit > 1000:
            raise SamQueryError("SAM limit must be between 1 and 1000.")
        if offset < 0:
            raise SamQueryError("SAM offset must be a non-negative page index.")
        if (posted_to - posted_from).days > 365:
            raise SamQueryError("SAM postedFrom/postedTo date range must not exceed 1 year.")
        params: Dict[str, Any] = {
            "api_key": self.settings.sam_api_key,
            "limit": limit,
            "offset": offset,
            "postedFrom": _date(posted_from),
            "postedTo": _date(posted_to),
        }
        if naics:
            params["ncode"] = str(naics)
            params["active"] = "true"
        return params

    def request_summary(self, endpoint: str, params: Dict[str, Any]) -> SamRequestSummary:
        return SamRequestSummary(
            endpoint=endpoint,
            params=_safe_params(params),
            api_key_present=bool(params.get("api_key")),
            api_key_status="configured" if params.get("api_key") else "missing",
        )

    def validate_api_key(self) -> tuple[bool, str]:
        try:
            end = datetime.now()
            start = end - timedelta(days=2)
            params = self.build_search_params(posted_from=start, posted_to=end, limit=1, offset=0, naics="541511")
            response = self._get(params, allow_retry=False)
            summary = classify_response(response)
            if summary.classification in {"ok_records", "ok_no_records", "structured_no_data_or_not_found"}:
                return True, "SAM API key accepted and endpoint returned an API-level response."
            return False, summary.error_message
        except SamError as exc:
            return False, str(exc)
        except Exception as exc:
            return False, f"SAM API validation failed: {exc}"

    def fetch_naics(self, naics: str, days_back: int) -> QueryFetchResult:
        started = time.monotonic()
        end = datetime.now()
        start = end - timedelta(days=days_back)
        page_size = min(1000, max(1, self.settings.sam_page_size), max(1, self.settings.max_results_per_query))
        offset = 0
        records: List[Dict[str, Any]] = []
        request_count = 0
        status = "success"
        error_message = ""

        while len(records) < self.settings.max_results_per_query:
            limit = min(page_size, self.settings.max_results_per_query - len(records))
            try:
                params = self.build_search_params(
                    posted_from=start,
                    posted_to=end,
                    limit=limit,
                    offset=offset,
                    naics=naics,
                )
                response = self._get(params)
                request_count += 1
                summary = classify_response(response)
                if summary.classification == "ok_no_records":
                    break
                if summary.classification != "ok_records":
                    raise response_to_exception(summary)
                payload = response.json()
                page = payload.get("opportunitiesData", []) or []
                records.extend(page)
                total = int(payload.get("totalRecords", len(records)) or 0)
                if not page or len(records) >= total:
                    break
                offset += len(page)
                time.sleep(max(0.0, self.settings.request_delay_seconds))
            except SamError as exc:
                status = "failed"
                error_message = str(exc)
                log.warning("SAM fetch failed for NAICS %s at offset %s: %s", naics, offset, exc)
                break
            except Exception as exc:
                status = "failed"
                error_message = str(exc)
                log.warning("SAM fetch failed for NAICS %s at offset %s: %s", naics, offset, exc)
                break

        return QueryFetchResult(
            naics=naics,
            status=status,
            records=records,
            request_count=request_count,
            error_message=error_message,
            duration_seconds=time.monotonic() - started,
        )

    def diagnose(
        self,
        endpoints: Optional[List[str]] = None,
        output_dir: Optional[Path] = None,
    ) -> tuple[int, Dict[str, Any]]:
        endpoints = endpoints or [self.settings.sam_api_base_url, OFFICIAL_PRODUCTION_ENDPOINT, LEGACY_PROD_ENDPOINT]
        endpoints = list(dict.fromkeys(endpoints))
        output_dir = output_dir or (self.settings.root / "reports" / "diagnostics")
        output_dir.mkdir(parents=True, exist_ok=True)

        report: Dict[str, Any] = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "env_exists": (self.settings.root / ".env").exists(),
            "sam_api_key_present": bool(self.settings.sam_api_key),
            "sam_api_key_status": "configured_compromised_rotate_before_production" if self.settings.sam_api_key else "missing",
            "configured_endpoint": self.settings.sam_api_base_url,
            "official_endpoint": OFFICIAL_PRODUCTION_ENDPOINT,
            "legacy_endpoint": LEGACY_PROD_ENDPOINT,
            "endpoints": [],
            "conclusion": "",
        }
        if not report["env_exists"] or not self.settings.sam_api_key:
            report["conclusion"] = "configuration_failure"
            self._write_diagnostic_reports(output_dir, report)
            return DIAG_CONFIG, report

        end = datetime.now()
        start = end - timedelta(days=1)
        exit_code = DIAG_ENDPOINT
        any_api_level = False
        any_auth_failure = False
        any_query_failure = False
        any_service_failure = False
        any_network_failure = False

        for endpoint in endpoints:
            params = self.build_search_params(posted_from=start, posted_to=end, limit=1, offset=0)
            diag = self._diagnose_endpoint(endpoint, params)
            report["endpoints"].append(self._endpoint_diag_dict(diag))
            classification = diag.response.classification
            if classification in {"ok_records", "ok_no_records", "structured_no_data_or_not_found"}:
                any_api_level = True
                exit_code = DIAG_OK
            elif classification in {"authentication_error", "authorization_error"}:
                any_auth_failure = True
            elif classification == "query_error":
                any_query_failure = True
            elif classification == "service_error" or classification == "rate_limited":
                any_service_failure = True
            elif diag.network_error or not diag.dns_ok or not diag.tls_ok:
                any_network_failure = True

        if any_api_level:
            report["conclusion"] = "api_validated"
            exit_code = DIAG_OK
        elif any_auth_failure:
            report["conclusion"] = "api_key_or_account_access_blocked"
            exit_code = DIAG_AUTH
        elif any_query_failure:
            report["conclusion"] = "query_validation_failure"
            exit_code = DIAG_QUERY
        elif any_service_failure:
            report["conclusion"] = "sam_service_failure"
            exit_code = DIAG_SERVICE
        elif any_network_failure:
            report["conclusion"] = "network_or_tls_failure"
            exit_code = DIAG_NETWORK
        else:
            report["conclusion"] = "endpoint_or_routing_failure"
            exit_code = DIAG_ENDPOINT

        self._write_diagnostic_reports(output_dir, report)
        return exit_code, report

    def _diagnose_endpoint(self, endpoint: str, params: Dict[str, Any]) -> SamEndpointDiagnostic:
        diag = SamEndpointDiagnostic(endpoint=endpoint, request=self.request_summary(endpoint, params))
        parsed = urlparse(endpoint)
        host = parsed.hostname or ""
        try:
            addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
            diag.dns_ok = True
            diag.dns_addresses = sorted({item[4][0] for item in addresses})
        except OSError as exc:
            diag.network_error = f"DNS resolution failed: {exc}"
            return diag

        try:
            context = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=min(10, self.settings.request_timeout_seconds)) as sock:
                with context.wrap_socket(sock, server_hostname=host) as tls:
                    diag.tls_ok = True
                    diag.tls_version = tls.version() or ""
        except OSError as exc:
            diag.tls_error = f"TLS connection failed: {exc}"
            return diag

        try:
            started = time.monotonic()
            getter = self.session.get if self.session is not None else requests.get
            response = getter(
                endpoint,
                params=params,
                timeout=self.settings.request_timeout_seconds,
            )
            summary = classify_response(response)
            summary.elapsed_seconds = round(time.monotonic() - started, 3)
            diag.response = summary
        except requests.exceptions.Timeout as exc:
            diag.network_error = f"Request timed out: {exc}"
            diag.response.classification = "network_timeout"
        except requests.exceptions.ConnectionError as exc:
            diag.network_error = f"Connection failed: {exc}"
            diag.response.classification = "network_connection_error"
        except requests.RequestException as exc:
            diag.network_error = f"Request failed: {exc}"
            diag.response.classification = "network_request_error"
        return diag

    def _endpoint_diag_dict(self, diag: SamEndpointDiagnostic) -> Dict[str, Any]:
        return {
            "endpoint": diag.endpoint,
            "request": diag.request.__dict__,
            "dns_ok": diag.dns_ok,
            "dns_addresses": diag.dns_addresses,
            "tls_ok": diag.tls_ok,
            "tls_version": diag.tls_version,
            "tls_error": diag.tls_error,
            "network_error": diag.network_error,
            "response": diag.response.__dict__,
        }

    def _write_diagnostic_reports(self, output_dir: Path, report: Dict[str, Any]) -> None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = output_dir / f"sam_diagnostic_{timestamp}.json"
        md_path = output_dir / f"sam_diagnostic_{timestamp}.md"
        json_path.write_text(json.dumps(report, indent=2, ensure_ascii=True, default=str), encoding="utf-8")
        md_path.write_text(self._render_diagnostic_markdown(report), encoding="utf-8")

    def _render_diagnostic_markdown(self, report: Dict[str, Any]) -> str:
        lines = [
            "# SAM.gov Diagnostic Report",
            "",
            f"Generated: {report['generated_at']}",
            f"Conclusion: `{report['conclusion']}`",
            f"`.env` present: `{report['env_exists']}`",
            f"SAM key present: `{report['sam_api_key_present']}`",
            "SAM key status: existing key is treated as compromised and must be revoked/regenerated before production use.",
            "",
            "## Endpoints",
            "",
        ]
        for item in report.get("endpoints", []):
            response = item["response"]
            lines.extend(
                [
                    f"### {item['endpoint']}",
                    "",
                    f"- DNS: `{item['dns_ok']}` {', '.join(item.get('dns_addresses', []))}",
                    f"- TLS: `{item['tls_ok']}` {item.get('tls_version', '')}",
                    f"- HTTP status: `{response.get('status_code')}`",
                    f"- Classification: `{response.get('classification')}`",
                    f"- Content-Type: `{response.get('content_type')}`",
                    f"- Body length: `{response.get('body_length')}`",
                    f"- JSON present: `{response.get('json_present')}`",
                    f"- Total records: `{response.get('total_records')}`",
                    f"- Error: {response.get('error_message') or 'none'}",
                    "",
                ]
            )
        return "\n".join(lines)

    def _get(self, params: Dict[str, Any], allow_retry: bool = True) -> requests.Response:
        attempts = self.settings.max_retries if allow_retry else 1
        delay = max(0.5, self.settings.request_delay_seconds)
        last_response: Optional[requests.Response] = None
        for attempt in range(1, attempts + 1):
            try:
                getter = self.session.get if self.session is not None else requests.get
                response = getter(
                    self.settings.sam_api_base_url,
                    params=params,
                    timeout=self.settings.request_timeout_seconds,
                )
            except requests.exceptions.Timeout as exc:
                if attempt < attempts:
                    time.sleep(delay)
                    delay = min(delay * 2, 60)
                    continue
                raise SamNetworkError(f"SAM request timed out: {exc}") from exc
            except requests.exceptions.ConnectionError as exc:
                raise SamNetworkError(f"SAM connection failed: {exc}") from exc
            last_response = response
            if response.status_code == 429:
                if attempt >= attempts:
                    return response
                retry_after = response.headers.get("Retry-After")
                wait = int(retry_after) if retry_after and retry_after.isdigit() else delay
                log.warning("SAM rate limit response received; waiting %s seconds before retry.", wait)
                time.sleep(wait)
            elif response.status_code >= 500 and attempt < attempts:
                time.sleep(delay)
            else:
                return response
            delay = min(delay * 2, 60)
        if last_response is None:
            raise SamNetworkError("No SAM response was received.")
        return last_response
