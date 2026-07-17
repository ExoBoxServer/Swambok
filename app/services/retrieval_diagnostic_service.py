from __future__ import annotations

import csv
import json
from collections import defaultdict
from datetime import datetime, timedelta
from html import escape
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from ..config import Settings
from ..intelligence.profiles import ProfileStore
from ..sources.sam_gov import SamGovClient, classify_response


def _notice_id(record: Dict[str, Any]) -> str:
    return str(record.get("noticeId") or record.get("notice_id") or record.get("id") or "").strip()


def _returned_naics(record: Dict[str, Any]) -> str:
    return str(record.get("naicsCode") or record.get("naics") or "").strip()


class RetrievalDiagnosticService:
    def __init__(self, settings: Settings, client: Optional[SamGovClient] = None):
        self.settings = settings
        self.client = client or SamGovClient(settings)
        self.profiles = ProfileStore(settings.root / "config")

    def run(
        self,
        *,
        naics_codes: Optional[Iterable[str]] = None,
        days_back: int = 2,
        limit: int = 1,
        report_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        codes = [str(code).strip() for code in (naics_codes or self.profiles.naics_codes()) if str(code).strip()]
        if not codes:
            raise RuntimeError("No NAICS codes were provided for retrieval diagnostic.")
        limit = max(1, min(100, int(limit)))
        days_back = max(1, min(30, int(days_back)))
        end = datetime.now()
        start = end - timedelta(days=days_back)

        notice_to_codes: Dict[str, set[str]] = defaultdict(set)
        query_rows: List[Dict[str, Any]] = []
        for code in codes:
            params = self.client.build_search_params(
                posted_from=start,
                posted_to=end,
                limit=limit,
                offset=0,
                naics=code,
            )
            started = datetime.now()
            try:
                response = self.client._get(params)
                summary = classify_response(response)
                payload = response.json() if summary.json_present else {}
                records = payload.get("opportunitiesData", []) if isinstance(payload, dict) else []
                if not isinstance(records, list):
                    records = []
                notice_ids = [_notice_id(record) for record in records if _notice_id(record)]
                for notice_id in notice_ids:
                    notice_to_codes[notice_id].add(code)
                returned_codes = sorted({_returned_naics(record) for record in records if _returned_naics(record)})
                mismatch_count = sum(1 for record in records if _returned_naics(record) and _returned_naics(record) != code)
                query_rows.append(
                    {
                        "requested_naics": code,
                        "status": "success" if summary.classification in {"ok_records", "ok_no_records"} else "warning",
                        "method": "GET",
                        "endpoint": self.settings.sam_api_base_url,
                        "status_code": summary.status_code,
                        "classification": summary.classification,
                        "content_type": summary.content_type,
                        "total_records": summary.total_records,
                        "record_count": len(records),
                        "unique_notice_ids": len(set(notice_ids)),
                        "returned_naics_codes": returned_codes,
                        "returned_naics_mismatch_count": mismatch_count,
                        "sample_notice_ids": notice_ids[:5],
                        "error_message": summary.error_message,
                        "duration_seconds": round((datetime.now() - started).total_seconds(), 3),
                    }
                )
            except Exception as exc:
                query_rows.append(
                    {
                        "requested_naics": code,
                        "status": "failed",
                        "method": "GET",
                        "endpoint": self.settings.sam_api_base_url,
                        "status_code": None,
                        "classification": "exception",
                        "content_type": "",
                        "total_records": None,
                        "record_count": 0,
                        "unique_notice_ids": 0,
                        "returned_naics_codes": [],
                        "returned_naics_mismatch_count": 0,
                        "sample_notice_ids": [],
                        "error_message": str(exc),
                        "duration_seconds": round((datetime.now() - started).total_seconds(), 3),
                    }
                )

        overlapping = {
            notice_id: sorted(codes_for_notice)
            for notice_id, codes_for_notice in notice_to_codes.items()
            if len(codes_for_notice) > 1
        }
        failed = sum(1 for row in query_rows if row["status"] == "failed")
        mismatch_total = sum(int(row.get("returned_naics_mismatch_count") or 0) for row in query_rows)
        duplicate_total = sum(len(codes_for_notice) - 1 for codes_for_notice in notice_to_codes.values() if len(codes_for_notice) > 1)
        if failed:
            conclusion = "partial_failure"
        elif mismatch_total:
            conclusion = "returned_naics_mismatch_detected"
        elif duplicate_total:
            conclusion = "cross_naics_overlap_detected"
        else:
            conclusion = "retrieval_verified"

        output_dir = self._report_dir(report_dir)
        summary = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "endpoint": self.settings.sam_api_base_url,
            "method": "GET",
            "days_back": days_back,
            "limit": limit,
            "requested_naics_count": len(codes),
            "query_count": len(query_rows),
            "failed_queries": failed,
            "records_returned": sum(int(row.get("record_count") or 0) for row in query_rows),
            "unique_notice_ids": len(notice_to_codes),
            "cross_naics_overlap_count": duplicate_total,
            "returned_naics_mismatch_count": mismatch_total,
            "conclusion": conclusion,
        }
        artifacts = self._write_artifacts(output_dir, summary, query_rows, overlapping)
        return {"summary": summary, "queries": query_rows, "overlapping_notice_ids": overlapping, "artifacts": artifacts}

    def _report_dir(self, report_dir: Optional[Path]) -> Path:
        if report_dir is not None:
            output = report_dir
        else:
            stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
            output = self.settings.reports_dir / "retrieval_diagnostics" / stamp
        output.mkdir(parents=True, exist_ok=True)
        return output

    def _write_artifacts(
        self,
        report_dir: Path,
        summary: Dict[str, Any],
        query_rows: List[Dict[str, Any]],
        overlapping: Dict[str, List[str]],
    ) -> Dict[str, str]:
        json_path = report_dir / "retrieval_diagnostic.json"
        csv_path = report_dir / "retrieval_diagnostic.csv"
        html_path = report_dir / "retrieval_diagnostic.html"
        payload = {"summary": summary, "queries": query_rows, "overlapping_notice_ids": overlapping}
        json_path.write_text(json.dumps(payload, ensure_ascii=True, indent=2, default=str), encoding="utf-8")
        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            fieldnames = [
                "requested_naics",
                "status",
                "status_code",
                "classification",
                "total_records",
                "record_count",
                "unique_notice_ids",
                "returned_naics_codes",
                "returned_naics_mismatch_count",
                "sample_notice_ids",
                "error_message",
                "duration_seconds",
            ]
            writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(query_rows)
        html_path.write_text(self._render_html(summary, query_rows, overlapping), encoding="utf-8")
        return {"json": str(json_path), "csv": str(csv_path), "html": str(html_path)}

    def _render_html(self, summary: Dict[str, Any], query_rows: List[Dict[str, Any]], overlapping: Dict[str, List[str]]) -> str:
        query_html = "".join(
            "<tr>"
            f"<td>{escape(str(row['requested_naics']))}</td>"
            f"<td>{escape(str(row['status']))}</td>"
            f"<td>{escape(str(row['status_code']))}</td>"
            f"<td>{escape(str(row['classification']))}</td>"
            f"<td>{escape(str(row['record_count']))}</td>"
            f"<td>{escape(str(row['unique_notice_ids']))}</td>"
            f"<td>{escape(', '.join(row.get('returned_naics_codes') or []))}</td>"
            f"<td>{escape(str(row['returned_naics_mismatch_count']))}</td>"
            "</tr>"
            for row in query_rows
        )
        overlap_html = "".join(
            f"<li>{escape(notice_id)}: {escape(', '.join(codes))}</li>"
            for notice_id, codes in list(overlapping.items())[:50]
        ) or "<li>No cross-NAICS overlap in sampled records.</li>"
        return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>CTG Retrieval Diagnostic</title>
  <style>
    body {{ margin: 0; background: #f3f5f8; color: #172033; font: 14px/1.45 "Segoe UI", Arial, sans-serif; }}
    header {{ background: #172033; color: white; padding: 24px 32px; }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 22px; }}
    table {{ width: 100%; border-collapse: collapse; background: white; }}
    th, td {{ border-bottom: 1px solid #d8dee8; padding: 8px 10px; text-align: left; vertical-align: top; }}
    th {{ background: #e9eef7; font-size: 12px; text-transform: uppercase; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px; margin-top: 16px; }}
    .metric {{ background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.2); border-radius: 8px; padding: 12px; }}
    .metric strong {{ display: block; font-size: 24px; }}
  </style>
</head>
<body>
  <header>
    <h1>CTG Retrieval Diagnostic</h1>
    <p>Generated {escape(str(summary['generated_at']))}</p>
    <div class="grid">
      <div class="metric"><strong>{summary['query_count']}</strong>Queries</div>
      <div class="metric"><strong>{summary['records_returned']}</strong>Records</div>
      <div class="metric"><strong>{summary['unique_notice_ids']}</strong>Unique notices</div>
      <div class="metric"><strong>{summary['cross_naics_overlap_count']}</strong>Cross-NAICS overlaps</div>
      <div class="metric"><strong>{summary['returned_naics_mismatch_count']}</strong>NAICS mismatches</div>
    </div>
  </header>
  <main>
    <p><strong>Conclusion:</strong> {escape(str(summary['conclusion']))}</p>
    <p><strong>Endpoint:</strong> {escape(str(summary['endpoint']))} · <strong>Method:</strong> GET</p>
    <h2>Queries</h2>
    <table>
      <tr><th>Requested NAICS</th><th>Status</th><th>HTTP</th><th>Classification</th><th>Records</th><th>Unique IDs</th><th>Returned NAICS</th><th>Mismatches</th></tr>
      {query_html}
    </table>
    <h2>Sampled Cross-NAICS Overlap</h2>
    <ul>{overlap_html}</ul>
  </main>
</body>
</html>"""
