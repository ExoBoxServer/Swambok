from __future__ import annotations

from .config import Settings
from .db import Database, new_id, utc_now
from .evaluation import DecisionEngine
from .repository import Repository
from .sources import FixtureOpportunitySource, GrantsGovSource, SamGovSource, SourceFetchResult


class IngestionService:
    def __init__(self, database: Database, settings: Settings):
        self.db = database
        self.settings = settings
        self.repo = Repository(database, settings)
        self.engine = DecisionEngine()

    def ingest(self, source: str = "auto", **filters) -> list[SourceFetchResult]:
        selected = source.lower()
        if selected == "auto":
            selected = "fixtures" if self.settings.demo_mode else "all"
        adapters = []
        if selected in {"fixtures", "all"} and (selected == "fixtures" or self.settings.demo_mode):
            adapters.append(FixtureOpportunitySource(self.settings.fixture_dir / "opportunities.json"))
        if selected in {"sam", "all"}:
            adapters.append(SamGovSource(self.settings.sam_api_key, self.settings.sam_api_url))
        if selected in {"grants", "all"}:
            adapters.append(GrantsGovSource(self.settings.grants_api_key, self.settings.grants_api_url))
        if not adapters:
            raise ValueError("source must be auto, fixtures, sam, grants, or all")

        results: list[SourceFetchResult] = []
        for adapter in adapters:
            run_id = new_id("run")
            started = utc_now()
            self.db.execute(
                "INSERT INTO source_runs(id,source,mode,status,records,started_at) VALUES(?,?,?,'running',0,?)",
                (run_id, adapter.name, "fixture" if isinstance(adapter, FixtureOpportunitySource) else "live", started),
            )
            result = adapter.fetch(**filters)
            accepted = 0
            duplicates = 0
            amended = 0
            rejected = 0
            for opportunity in result.opportunities:
                try:
                    outcome = self.repo.upsert_opportunity(opportunity)
                    duplicates += int(outcome == "duplicate")
                    amended += int(outcome == "amended")
                    accepted += int(outcome != "duplicate")
                    for row in self.db.all("SELECT organization_id FROM profiles WHERE profile_type='organization' AND organization_id IS NOT NULL"):
                        profile = self.repo.organization_profile(row["organization_id"])
                        self.repo.save_evaluation(row["organization_id"], self.engine.evaluate(opportunity, profile))
                        if outcome == "amended":
                            self.repo.create_notification(
                                row["organization_id"], "amendment_posted", f"{opportunity.title} changed",
                                "Source fields changed and the opportunity was re-evaluated. Review the amendment before relying on an earlier human decision.",
                                "opportunity", opportunity.id, fixture_backed=opportunity.fixture_backed,
                            )
                except Exception as exc:
                    rejected += 1
                    result.errors.append(f"{opportunity.source_id}: {type(exc).__name__}: {exc}")
            status = "partial" if result.partial or result.errors else "success"
            self.db.execute(
                """UPDATE source_runs SET status=?,records=?,error_summary=?,completed_at=?,records_received=?,
                   records_accepted=?,records_rejected=?,duplicate_count=?,schema_failures=?,stale_count=? WHERE id=?""",
                (status, accepted, "; ".join(result.errors)[:2000] or None, utc_now(), len(result.opportunities),
                 accepted, rejected, duplicates, rejected, amended, run_id),
            )
            self.db.audit("opportunity.ingested", "source_run", run_id, organization_id=None, actor_user_id=None, after={"source": adapter.name, "mode": result.mode, "received": len(result.opportunities), "accepted": accepted, "duplicates": duplicates, "amended": amended, "rejected": rejected, "partial": result.partial}, source="ingestion")
            results.append(result)
        return results
