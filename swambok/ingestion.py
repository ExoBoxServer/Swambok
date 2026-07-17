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
            for opportunity in result.opportunities:
                self.repo.upsert_opportunity(opportunity)
                for row in self.db.all("SELECT organization_id FROM profiles WHERE profile_type='organization' AND organization_id IS NOT NULL"):
                    profile = self.repo.organization_profile(row["organization_id"])
                    self.repo.save_evaluation(row["organization_id"], self.engine.evaluate(opportunity, profile))
            status = "partial" if result.partial or result.errors else "success"
            self.db.execute(
                "UPDATE source_runs SET status=?,records=?,error_summary=?,completed_at=? WHERE id=?",
                (status, len(result.opportunities), "; ".join(result.errors)[:2000] or None, utc_now(), run_id),
            )
            self.db.audit("opportunity.ingested", "source_run", run_id, organization_id=None, actor_user_id=None, after={"source": adapter.name, "mode": result.mode, "records": len(result.opportunities), "partial": result.partial}, source="ingestion")
            results.append(result)
        return results
