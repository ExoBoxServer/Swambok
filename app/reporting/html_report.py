from __future__ import annotations

from datetime import datetime
from html import escape
from pathlib import Path
from typing import Any, Dict, Iterable, List


ACTIONABLE = {"PURSUE", "REVIEW", "PARTNER", "TEAM"}
IGNORED_OR_DISQUALIFIED = {"IGNORE", "NON-CORE", "DISQUALIFIED", "SKIP"}
SECTION_GROUPS = [
    ("Prime Ready", "prime-ready", {"PURSUE"}),
    ("Review Next", "review", {"REVIEW"}),
    ("Partner / Team Path", "partner-team", {"PARTNER", "TEAM"}),
    ("Watchlist", "market-intelligence", {"WATCH"}),
    ("Non-Core / Ignored", "non-core", {"NON-CORE", "IGNORE", "SKIP"}),
    ("Disqualified", "disqualified", {"DISQUALIFIED"}),
]


def _e(value: Any) -> str:
    return escape("" if value is None else str(value), quote=True)


def _norm(value: Any) -> str:
    return str(value or "").strip().lower().replace("_", "-").replace(" ", "-")


def _bool_attr(value: Any) -> str:
    return "true" if bool(value) else "false"


def _tags(items: Iterable[str], class_name: str) -> str:
    return "".join(f'<span class="tag {class_name}">{_e(item)}</span>' for item in items)


def _row_changes(row: Dict[str, Any]) -> List[Dict[str, Any]]:
    changes = row.get("changes") or []
    return [change for change in changes if isinstance(change, dict)]


def _is_new(row: Dict[str, Any]) -> bool:
    if "is_new" in row:
        return bool(row.get("is_new"))
    return any(change.get("change_type") == "new_opportunity" for change in _row_changes(row))


def _is_changed(row: Dict[str, Any]) -> bool:
    if "is_changed" in row:
        return bool(row.get("is_changed"))
    changes = _row_changes(row)
    return bool(changes) and not _is_new(row)


def _recommendation(row: Dict[str, Any]) -> str:
    return str(row.get("recommendation") or "UNSCORED").upper()


def _bucket_for_recommendation(recommendation: str) -> str:
    if recommendation == "PURSUE":
        return "prime-ready"
    if recommendation == "REVIEW":
        return "review"
    if recommendation == "PARTNER":
        return "partner"
    if recommendation == "TEAM":
        return "team"
    if recommendation == "WATCH":
        return "market-intelligence"
    if recommendation == "DISQUALIFIED":
        return "disqualified"
    if recommendation in {"IGNORE", "NON-CORE", "SKIP"}:
        return "non-core"
    return "other"


def _card(row: Dict[str, Any]) -> str:
    score = int(row.get("overall_score") or 0)
    recommendation = _recommendation(row)
    recommendation_norm = _norm(recommendation)
    bucket = _bucket_for_recommendation(recommendation)
    css = recommendation_norm
    reasons = row.get("reasons", [])[:5]
    risks = row.get("risks", [])[:5]
    blockers = row.get("blockers", [])[:5]
    changes = _row_changes(row)[:5]
    matched = row.get("matched_capabilities", [])[:6]
    link = row.get("sam_link") or "#"
    return f"""
    <article class="opp {css}"
      data-recommendation="{_e(recommendation_norm)}"
      data-bucket="{_e(bucket)}"
      data-is-new="{_bool_attr(_is_new(row))}"
      data-is-changed="{_bool_attr(_is_changed(row))}">
      <div class="opp-head">
        <div class="score">{score}</div>
        <div>
          <div class="rec">{_e(recommendation)} - {_e(row.get("pursuit_model", ""))}</div>
          <h3>{_e(row.get("title"))}</h3>
          <p class="muted">{_e(row.get("agency"))} · {_e(row.get("notice_type"))}</p>
        </div>
      </div>
      <div class="meta">
        <span>NAICS {_e(row.get("naics"))}</span>
        <span>{_e(row.get("capability_lane"))}</span>
        <span>Posted {_e(row.get("posted_date"))}</span>
        <span>Deadline {_e(row.get("response_deadline") or "Unknown")}</span>
        <span>{_e(row.get("set_aside") or "No set-aside shown")}</span>
        <span>{_e(row.get("eligibility_status") or "eligibility unknown")}</span>
      </div>
      <div class="tags">
        {_tags(matched, "capability")}
        {_tags(reasons, "good")}
        {_tags(risks, "risk")}
        {_tags(blockers, "blocker")}
        {_tags([c.get("summary", "") for c in changes], "change")}
      </div>
      <div class="sizing">
        <span>Value: {_e(row.get("likely_value_band"))}</span>
        <span>Bid: {_e(row.get("bid_effort"))}</span>
        <span>Delivery: {_e(row.get("delivery_complexity"))}</span>
        <span>Capital: {_e(row.get("working_capital_pressure"))}</span>
      </div>
      <p class="next">{_e(row.get("next_action") or "")}</p>
      <a href="{_e(link)}" rel="noreferrer" target="_blank">View on SAM.gov</a>
    </article>
    """


def _section(title: str, section_key: str, rows: List[Dict[str, Any]]) -> str:
    if not rows:
        return ""
    cards = "\n".join(_card(row) for row in rows)
    return f"""
    <section class="opportunity-section" data-section="{_e(section_key)}">
      <h2>{_e(title)} <span class="section-count">({len(rows)})</span></h2>
      {cards}
    </section>
    """


def _sections(opportunities: List[Dict[str, Any]]) -> str:
    grouped_recommendations = set().union(*(recommendations for _, _, recommendations in SECTION_GROUPS))
    output = []
    for title, section_key, recommendations in SECTION_GROUPS:
        rows = [row for row in opportunities if _recommendation(row) in recommendations]
        output.append(_section(title, section_key, rows))
    remainder = [row for row in opportunities if _recommendation(row) not in grouped_recommendations]
    output.append(_section("Other", "other", remainder))
    return "\n".join(item for item in output if item) or '<p class="empty">No opportunities matched this scan.</p>'


def _filter_count(opportunities: List[Dict[str, Any]], filter_key: str) -> int:
    if filter_key == "all":
        return len(opportunities)
    if filter_key == "new":
        return sum(1 for row in opportunities if _is_new(row))
    if filter_key == "changed":
        return sum(1 for row in opportunities if _is_changed(row))
    if filter_key == "actionable":
        return sum(1 for row in opportunities if _recommendation(row) in ACTIONABLE)
    if filter_key == "market-intelligence":
        return sum(1 for row in opportunities if _recommendation(row) == "WATCH")
    if filter_key == "ignored-disqualified":
        return sum(1 for row in opportunities if _recommendation(row) in IGNORED_OR_DISQUALIFIED)
    if filter_key == "non-core":
        return sum(1 for row in opportunities if _recommendation(row) in {"IGNORE", "NON-CORE", "SKIP"})
    if filter_key == "prime-ready":
        return sum(1 for row in opportunities if _recommendation(row) == "PURSUE")
    if filter_key == "pursue":
        return sum(1 for row in opportunities if _recommendation(row) == "PURSUE")
    if filter_key == "review":
        return sum(1 for row in opportunities if _recommendation(row) == "REVIEW")
    if filter_key == "partner":
        return sum(1 for row in opportunities if _recommendation(row) == "PARTNER")
    if filter_key == "team":
        return sum(1 for row in opportunities if _recommendation(row) == "TEAM")
    if filter_key == "watch":
        return sum(1 for row in opportunities if _recommendation(row) == "WATCH")
    if filter_key == "disqualified":
        return sum(1 for row in opportunities if _recommendation(row) == "DISQUALIFIED")
    return 0


def _button(filter_key: str, label: str, count: int, *, kind: str = "metric") -> str:
    classes = "metric filter-button" if kind == "metric" else "control-button filter-button"
    aria = f"{label}: {count} matching opportunities"
    if kind == "metric":
        content = f"<strong>{_e(count)}</strong><span>{_e(label)}</span>"
    else:
        content = f"{_e(label)} <span>{_e(count)}</span>"
    return (
        f'<button type="button" class="{classes}" data-filter="{_e(filter_key)}" '
        f'aria-pressed="false" aria-label="{_e(aria)}">{content}</button>'
    )


def _metric_buttons(opportunities: List[Dict[str, Any]]) -> str:
    items = [
        ("all", "Total"),
        ("new", "New"),
        ("changed", "Changed"),
        ("pursue", "Prime-ready"),
        ("review", "Review"),
        ("partner", "Partner"),
        ("team", "Teaming"),
        ("watch", "Watch"),
        ("non-core", "Non-core"),
        ("disqualified", "Disqualified"),
    ]
    return "\n".join(_button(key, label, _filter_count(opportunities, key)) for key, label in items)


def _control_buttons(opportunities: List[Dict[str, Any]]) -> str:
    items = [
        ("all", "Show All"),
        ("actionable", "Actionable Only"),
        ("market-intelligence", "Market Intelligence"),
        ("ignored-disqualified", "Ignored / Disqualified"),
    ]
    return "\n".join(_button(key, label, _filter_count(opportunities, key), kind="control") for key, label in items)


def _script() -> str:
    return r"""
  <script>
    (function () {
      "use strict";

      var FILTERS = {
        "all": {
          hash: "",
          label: "all opportunities",
          match: function () { return true; }
        },
        "new": {
          hash: "new",
          label: "new opportunities",
          match: function (card) { return card.dataset.isNew === "true"; }
        },
        "changed": {
          hash: "changed",
          label: "changed opportunities",
          match: function (card) { return card.dataset.isChanged === "true"; }
        },
        "pursue": {
          hash: "pursue",
          label: "prime-ready opportunities",
          match: function (card) { return card.dataset.recommendation === "pursue"; }
        },
        "prime-ready": {
          hash: "pursue",
          label: "prime-ready opportunities",
          match: function (card) { return card.dataset.recommendation === "pursue"; }
        },
        "review": {
          hash: "review",
          label: "review opportunities",
          match: function (card) { return card.dataset.recommendation === "review"; }
        },
        "partner": {
          hash: "partner",
          label: "partner opportunities",
          match: function (card) { return card.dataset.recommendation === "partner"; }
        },
        "team": {
          hash: "team",
          label: "teaming opportunities",
          match: function (card) { return card.dataset.recommendation === "team"; }
        },
        "watch": {
          hash: "watch",
          label: "watch opportunities",
          match: function (card) { return card.dataset.recommendation === "watch"; }
        },
        "market-intelligence": {
          hash: "watch",
          label: "market-intelligence opportunities",
          match: function (card) { return card.dataset.recommendation === "watch"; }
        },
        "non-core": {
          hash: "non-core",
          label: "non-core opportunities",
          match: function (card) { return card.dataset.bucket === "non-core"; }
        },
        "disqualified": {
          hash: "disqualified",
          label: "disqualified opportunities",
          match: function (card) { return card.dataset.recommendation === "disqualified"; }
        },
        "actionable": {
          hash: "actionable",
          label: "actionable opportunities",
          match: function (card) {
            return ["pursue", "review", "partner", "team"].indexOf(card.dataset.recommendation) !== -1;
          }
        },
        "ignored-disqualified": {
          hash: "ignored-disqualified",
          label: "ignored or disqualified opportunities",
          match: function (card) {
            return ["ignore", "non-core", "disqualified", "skip"].indexOf(card.dataset.recommendation) !== -1;
          }
        }
      };
      var HASH_TO_FILTER = {
        "all": "all",
        "pursue": "pursue",
        "prime-ready": "pursue",
        "review": "review",
        "partner": "partner",
        "team": "team",
        "watch": "watch",
        "market-intelligence": "market-intelligence",
        "non-core": "non-core",
        "disqualified": "disqualified",
        "new": "new",
        "changed": "changed",
        "actionable": "actionable",
        "ignored-disqualified": "ignored-disqualified"
      };

      var activeFilter = "all";
      var cards = Array.prototype.slice.call(document.querySelectorAll(".opp"));
      var sections = Array.prototype.slice.call(document.querySelectorAll(".opportunity-section"));
      var buttons = Array.prototype.slice.call(document.querySelectorAll(".filter-button"));
      var resultCount = document.getElementById("result-count");
      var emptyState = document.getElementById("empty-state");
      var results = document.getElementById("opportunity-results");

      function filterFromHash() {
        var hash = (window.location.hash || "").replace(/^#/, "").toLowerCase();
        return HASH_TO_FILTER[hash] || "all";
      }

      function updateHash(filterKey) {
        var filter = FILTERS[filterKey] || FILTERS.all;
        var nextHash = filter.hash ? "#" + filter.hash : window.location.pathname + window.location.search;
        try {
          if (filter.hash) {
            window.history.replaceState(null, "", nextHash);
          } else {
            window.history.replaceState(null, "", nextHash);
          }
        } catch (error) {
          if (filter.hash) {
            window.location.hash = filter.hash;
          }
        }
      }

      function updateSections() {
        sections.forEach(function (section) {
          var visible = Array.prototype.some.call(section.querySelectorAll(".opp"), function (card) {
            return !card.hidden;
          });
          section.hidden = !visible;
        });
      }

      function updateButtons(filterKey) {
        buttons.forEach(function (button) {
          var isActive = button.dataset.filter === filterKey ||
            (filterKey === "pursue" && button.dataset.filter === "prime-ready") ||
            (filterKey === "watch" && button.dataset.filter === "market-intelligence");
          button.setAttribute("aria-pressed", isActive ? "true" : "false");
        });
      }

      function applyFilter(filterKey, options) {
        options = options || {};
        if (!FILTERS[filterKey]) {
          filterKey = "all";
        }
        activeFilter = filterKey;
        var filter = FILTERS[filterKey];
        var visibleCount = 0;

        cards.forEach(function (card) {
          var shouldShow = filter.match(card);
          card.hidden = !shouldShow;
          if (shouldShow) {
            visibleCount += 1;
          }
        });

        updateSections();
        updateButtons(filterKey);
        if (resultCount) {
          resultCount.textContent = "Showing " + visibleCount + " of " + cards.length + " " + filter.label + ".";
        }
        if (emptyState) {
          emptyState.hidden = visibleCount !== 0;
        }
        if (options.updateHash !== false) {
          updateHash(filterKey);
        }
        if (options.scroll && results) {
          results.scrollIntoView({ block: "start", behavior: "smooth" });
        }
      }

      buttons.forEach(function (button) {
        button.addEventListener("click", function () {
          var requested = button.dataset.filter || "all";
          var next = requested === activeFilter && requested !== "all" ? "all" : requested;
          applyFilter(next, { scroll: true, updateHash: true });
        });
      });

      window.addEventListener("hashchange", function () {
        applyFilter(filterFromHash(), { scroll: false, updateHash: false });
      });

      applyFilter(filterFromHash(), { scroll: false, updateHash: false });
    }());
  </script>
"""


def render_html_report(context: Dict[str, Any]) -> str:
    summary = context["summary"]
    opportunities = context["opportunities"]
    retrieval = context.get("retrieval_diagnostics", {})
    generated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cards = _sections(opportunities)
    errors = "".join(f"<li>{_e(error)}</li>" for error in context.get("errors", [])) or "<li>No operational errors reported.</li>"
    failed = "".join(f"<li>{_e(q.get('naics'))}: {_e(q.get('error_message'))}</li>" for q in context.get("failed_queries", [])) or "<li>No failed NAICS queries.</li>"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Computer_TG Opportunity Intelligence Report</title>
  <style>
    :root {{ color-scheme: light; --ink:#172033; --muted:#667085; --line:#d9dee8; --panel:#ffffff; --soft:#f4f7fb; --good:#0f766e; --risk:#b45309; --bad:#b42318; --blue:#1d4ed8; --active:#dbeafe; --active-line:#60a5fa; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:#eef2f7; color:var(--ink); font:14px/1.5 "Segoe UI", Arial, sans-serif; }}
    header {{ background:#172033; color:white; padding:28px 36px; }}
    h1 {{ margin:0 0 6px; font-size:28px; letter-spacing:0; }}
    h2 {{ margin:28px 0 12px; font-size:18px; }}
    h3 {{ margin:2px 0; font-size:16px; }}
    a {{ color:var(--blue); font-weight:600; }}
    button {{ font:inherit; }}
    .wrap {{ max-width:1180px; margin:0 auto; padding:0 20px; }}
    .sub {{ color:#cbd5e1; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:10px; margin:18px 0 0; }}
    .metric {{ appearance:none; color:white; text-align:left; background:rgba(255,255,255,.1); border:1px solid rgba(255,255,255,.2); border-radius:8px; padding:12px; cursor:pointer; transition:transform .12s ease, border-color .12s ease, background .12s ease; }}
    .metric strong {{ display:block; font-size:24px; }}
    .metric span {{ display:block; }}
    .metric:hover {{ transform:translateY(-1px); background:rgba(255,255,255,.16); }}
    .metric:focus-visible,.control-button:focus-visible {{ outline:3px solid #facc15; outline-offset:2px; }}
    .metric[aria-pressed="true"] {{ background:rgba(96,165,250,.35); border-color:#bfdbfe; box-shadow:0 0 0 1px rgba(191,219,254,.75) inset; }}
    main {{ padding:24px 0 48px; }}
    .panel {{ background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:16px; margin-bottom:16px; }}
    .controls {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:10px 0 4px; }}
    .control-button {{ appearance:none; border:1px solid var(--line); border-radius:8px; background:#f8fafc; color:var(--ink); padding:8px 10px; font-weight:700; cursor:pointer; transition:transform .12s ease, background .12s ease, border-color .12s ease; }}
    .control-button:hover {{ transform:translateY(-1px); background:#eef6ff; }}
    .control-button[aria-pressed="true"] {{ background:var(--active); border-color:var(--active-line); color:#0f3f87; }}
    .control-button span {{ color:var(--muted); font-weight:600; }}
    #result-count {{ font-weight:700; margin:8px 0 0; }}
    .opp {{ background:white; border:1px solid var(--line); border-left:5px solid #98a2b3; border-radius:8px; padding:16px; margin-bottom:12px; }}
    .opp.pursue {{ border-left-color:#0f766e; }}
    .opp.review {{ border-left-color:#1d4ed8; }}
    .opp.watch {{ border-left-color:#b45309; }}
    .opp.team,.opp.partner {{ border-left-color:#7c3aed; }}
    .opp.skip,.opp.disqualified,.opp.ignore,.opp.non-core {{ border-left-color:#b42318; }}
    .opp-head {{ display:grid; grid-template-columns:56px 1fr; gap:14px; align-items:start; }}
    .score {{ width:56px; height:56px; border-radius:8px; display:grid; place-items:center; background:#172033; color:white; font-weight:700; font-size:20px; }}
    .rec {{ color:var(--muted); text-transform:uppercase; font-size:12px; font-weight:700; letter-spacing:.05em; }}
    .muted {{ color:var(--muted); margin:0; }}
    .meta,.sizing {{ display:flex; flex-wrap:wrap; gap:8px 16px; color:var(--muted); margin:10px 0; font-size:12px; }}
    .tag {{ display:inline-block; border-radius:6px; padding:4px 8px; margin:3px 4px 3px 0; font-size:12px; border:1px solid var(--line); background:var(--soft); }}
    .tag.good {{ color:var(--good); border-color:#99f6e4; background:#ecfdf5; }}
    .tag.capability {{ color:#1d4ed8; border-color:#bfdbfe; background:#eff6ff; }}
    .tag.risk {{ color:var(--risk); border-color:#fed7aa; background:#fff7ed; }}
    .tag.blocker {{ color:var(--bad); border-color:#fecaca; background:#fff1f2; }}
    .tag.change {{ color:#1d4ed8; border-color:#bfdbfe; background:#eff6ff; }}
    ul {{ margin:8px 0 0; padding-left:20px; }}
    .empty {{ color:var(--muted); border:1px dashed var(--line); border-radius:8px; padding:14px; background:white; }}
    .next {{ margin:8px 0; color:var(--ink); font-weight:600; }}
    .opp[hidden],.opportunity-section[hidden],#empty-state[hidden] {{ display:none !important; }}
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <h1>Computer_TG Opportunity Intelligence</h1>
      <div class="sub">Internal government-opportunity scan generated {_e(generated)}</div>
      <div class="grid" role="toolbar" aria-label="Report bucket filters">
        {_metric_buttons(opportunities)}
      </div>
    </div>
  </header>
  <main class="wrap">
    <section class="panel">
      <h2>Run Status</h2>
      <p>Status: <strong>{_e(summary.get("status"))}</strong>. Duration: {_e(summary.get("duration_seconds"))} seconds. Request count: {_e(summary.get("request_count"))}.</p>
      <h2>Retrieval Verification</h2>
      <p>Queries: {_e(retrieval.get("query_count", summary.get("query_coverage", "")))}. Records returned: {_e(retrieval.get("records_returned", summary.get("total_records", "")))}. Cross-query duplicates: {_e(retrieval.get("cross_query_duplicate_count", "n/a"))}. Returned NAICS mismatches: {_e(retrieval.get("returned_naics_mismatch_count", "n/a"))}.</p>
      <div class="controls" role="toolbar" aria-label="Additional report filters">
        {_control_buttons(opportunities)}
      </div>
      <p id="result-count" aria-live="polite">Showing all {_e(len(opportunities))} opportunities.</p>
      <h2>Failed Queries</h2>
      <ul>{failed}</ul>
      <h2>Important Errors</h2>
      <ul>{errors}</ul>
    </section>
    <section id="opportunity-results" aria-labelledby="opportunity-results-title">
      <h2 id="opportunity-results-title">Opportunities by Action</h2>
      <p id="empty-state" class="empty" hidden>No opportunities match the selected filter.</p>
      {cards}
    </section>
  </main>
{_script()}
</body>
</html>"""


def write_html_report(path: Path, context: Dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_html_report(context), encoding="utf-8")
    return path
