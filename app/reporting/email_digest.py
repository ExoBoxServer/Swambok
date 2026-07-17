from __future__ import annotations

from html import escape
from typing import Any, Dict, List, Tuple


def _top(context: Dict[str, Any]) -> List[Dict[str, Any]]:
    actionable = [
        row
        for row in context["opportunities"]
        if row.get("recommendation") in {"PURSUE", "REVIEW", "PARTNER", "TEAM"}
    ]
    return sorted(actionable, key=lambda row: int(row.get("overall_score") or 0), reverse=True)[:5]


def render_email_digest(context: Dict[str, Any]) -> Tuple[str, str, str]:
    summary = context["summary"]
    status = summary.get("status", "unknown")
    subject = f"CTG OI scan {status}: {summary.get('new_count', 0)} new, {summary.get('changed_count', 0)} changed"
    top_rows = _top(context)
    urgent = [
        row for row in context["opportunities"]
        if row.get("deadline_urgent") and row.get("recommendation") in {"PURSUE", "REVIEW", "PARTNER", "TEAM"}
    ][:5]
    suppressed = [
        row
        for row in context["opportunities"]
        if row.get("recommendation") in {"NON-CORE", "IGNORE", "SKIP"}
    ]
    disqualified = [row for row in context["opportunities"] if row.get("recommendation") == "DISQUALIFIED"]
    errors = context.get("errors", []) + [
        f"NAICS {q.get('naics')}: {q.get('error_message')}"
        for q in context.get("failed_queries", [])
        if q.get("error_message")
    ]

    text_lines = [
        "Computer_TG Opportunity Intelligence scan digest",
        f"Status: {status}",
        f"New opportunities: {summary.get('new_count', 0)}",
        f"Changed opportunities: {summary.get('changed_count', 0)}",
        f"Watched changes: {summary.get('watched_changes', 0)}",
        f"High priority: {summary.get('high_priority_count', 0)}",
        f"Actionable review/partner: {summary.get('review_count', 0) + summary.get('teaming_count', 0)}",
        f"Suppressed non-core/ignored: {len(suppressed)}",
        f"Disqualified: {len(disqualified)}",
        "",
        "Top actionable opportunities:",
    ]
    for row in top_rows:
        text_lines.append(
            f"- {row.get('overall_score')} {row.get('recommendation')}: {row.get('title')} "
            f"[{', '.join(row.get('matched_capabilities', [])[:3])}] ({row.get('sam_link')})"
        )
    if urgent:
        text_lines.append("")
        text_lines.append("Urgent deadlines:")
        for row in urgent:
            text_lines.append(f"- {row.get('response_deadline')}: {row.get('title')}")
    if errors:
        text_lines.append("")
        text_lines.append("Important scan errors:")
        for error in errors[:8]:
            text_lines.append(f"- {error}")

    top_html = "".join(
        f"<li><strong>{escape(str(row.get('overall_score')))}</strong> {escape(str(row.get('recommendation')))}: "
        f"<a href=\"{escape(str(row.get('sam_link') or '#'))}\">{escape(str(row.get('title')))}</a></li>"
        for row in top_rows
    )
    urgent_html = "".join(f"<li>{escape(str(row.get('response_deadline')))}: {escape(str(row.get('title')))}</li>" for row in urgent)
    errors_html = "".join(f"<li>{escape(str(error))}</li>" for error in errors[:8]) or "<li>No important scan errors.</li>"
    html = f"""
    <html><body>
      <h2>Computer_TG Opportunity Intelligence</h2>
      <p><strong>Status:</strong> {escape(str(status))}</p>
      <ul>
        <li>New opportunities: {escape(str(summary.get('new_count', 0)))}</li>
        <li>Changed opportunities: {escape(str(summary.get('changed_count', 0)))}</li>
        <li>Watched changes: {escape(str(summary.get('watched_changes', 0)))}</li>
        <li>High priority: {escape(str(summary.get('high_priority_count', 0)))}</li>
        <li>Actionable review/partner: {escape(str(summary.get('review_count', 0) + summary.get('teaming_count', 0)))}</li>
        <li>Suppressed non-core/ignored: {escape(str(len(suppressed)))}</li>
        <li>Disqualified: {escape(str(len(disqualified)))}</li>
      </ul>
      <h3>Top actionable opportunities</h3>
      <ol>{top_html or '<li>No actionable opportunities in this scan.</li>'}</ol>
      <h3>Urgent deadlines</h3>
      <ul>{urgent_html or '<li>No urgent deadlines detected.</li>'}</ul>
      <h3>Important scan errors</h3>
      <ul>{errors_html}</ul>
      <p>The complete HTML report is attached.</p>
    </body></html>
    """
    return subject, "\n".join(text_lines), html
