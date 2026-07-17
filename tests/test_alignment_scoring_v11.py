from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.intelligence.normalizer import normalize_opportunity
from app.intelligence.profiles import ProfileStore
from app.intelligence.scoring import ACTIONABLE_RECOMMENDATIONS, OpportunityScorer


def _deadline() -> str:
    return (datetime.now(timezone.utc) + timedelta(days=21)).isoformat(timespec="seconds").replace("+00:00", "Z")


def _record(title: str, description: str, naics: str = "541519", set_aside: str = "Small Business Set-Aside", code: str = "SBA"):
    return {
        "noticeId": f"test-{abs(hash((title, description, naics))) % 10_000_000}",
        "solicitationNumber": "TEST-1",
        "title": title,
        "description": description,
        "department": "Test Agency",
        "subTier": "Sub Agency",
        "office": "Contracting Office",
        "type": "Solicitation",
        "postedDate": datetime.now(timezone.utc).date().isoformat(),
        "responseDeadLine": _deadline(),
        "archiveDate": "",
        "naicsCode": naics,
        "classificationCode": "DA01",
        "typeOfSetAside": code,
        "typeOfSetAsideDescription": set_aside,
        "placeOfPerformance": {"state": {"code": "MN"}, "country": {"code": "USA"}},
        "pointOfContact": [{"type": "primary", "fullName": "Jane Doe", "email": "jane@example.test"}],
        "uiLink": "https://sam.gov/opp/test",
        "resourceLinks": [],
        "active": True,
    }


@pytest.mark.parametrize(
    "title,description,naics",
    [
        ("Thomas Jefferson Drydock", "Drydock and ship repair services.", "541690"),
        ("Forestry Fuels Reduction", "Forestry fuels reduction and grounds work.", "541690"),
        ("Hazardous Waste Disposal", "Hazardous waste transportation and remediation.", "541690"),
        ("Concrete Entrance Berm", "Construct a concrete entrance berm.", "541690"),
        ("Rocket Parts Kit", "Rocket parts and missile system hardware.", "334111"),
        ("Bulk Helium", "Bulk helium gas cylinder supply.", "423430"),
        ("Janitorial Services", "Janitorial and custodial services.", "541611"),
        ("Aircraft Washing", "Aircraft washing and exterior wash services.", "811210"),
        ("Heavy Equipment Rental", "Heavy equipment rental with operator.", "423430"),
        ("Valve Hose Seal Spring Kit", "Ball valves, hoses, springs, seals, and gaskets.", "334118"),
        ("Mental Health Counselor", "Licensed mental-health counselor support services.", "541611"),
        ("Microscope Maintenance", "Microscope maintenance and laboratory equipment service.", "811210"),
    ],
)
def test_non_core_examples_do_not_become_actionable(settings_tmp, title, description, naics):
    profiles = ProfileStore(settings_tmp.root / "config")
    opp = normalize_opportunity(_record(title, description, naics), profiles)
    score = OpportunityScorer(profiles, settings_tmp).score(opp)

    assert score.overall_score <= 39
    assert score.recommendation in {"NON-CORE", "IGNORE", "DISQUALIFIED"}
    assert score.recommendation not in ACTIONABLE_RECOMMENDATIONS


@pytest.mark.parametrize(
    "title,description,naics",
    [
        ("Endpoint Support", "Provide endpoint support, help desk, and Windows deployment.", "541519"),
        ("Laptop Procurement", "Laptop procurement, workstation procurement, and hardware refresh.", "423430"),
        ("Systems Design", "Computer systems design and workflow automation services.", "541512"),
        ("Application Development", "Custom application development with database development and API integration.", "541511"),
        ("IT Asset Management", "IT asset management, software deployment, and device management.", "541513"),
        ("Workflow Governance", "Technology governance, compliance tracking, and workflow automation.", "541611"),
        ("Repair Support", "Computer repair, data migration, printer support, and operating system repair.", "811210"),
    ],
)
def test_technology_examples_remain_actionable(settings_tmp, title, description, naics):
    profiles = ProfileStore(settings_tmp.root / "config")
    opp = normalize_opportunity(_record(title, description, naics), profiles)
    score = OpportunityScorer(profiles, settings_tmp).score(opp)

    assert score.overall_score >= 50
    assert score.recommendation in ACTIONABLE_RECOMMENDATIONS
    assert score.matched_capabilities


def test_generic_terms_alone_do_not_pass_capability_gate(settings_tmp):
    profiles = ProfileStore(settings_tmp.root / "config")
    record = _record(
        "General System Support",
        "Provide support, maintenance, repair, component delivery, installation, and diagnostics for pump systems.",
        "541690",
    )
    opp = normalize_opportunity(record, profiles)
    score = OpportunityScorer(profiles, settings_tmp).score(opp)

    assert score.overall_score <= 39
    assert score.recommendation in {"NON-CORE", "IGNORE", "DISQUALIFIED"}


def test_ineligible_socioeconomic_set_aside_disqualifies(settings_tmp):
    profiles = ProfileStore(settings_tmp.root / "config")
    record = _record(
        "Endpoint Support SDVOSB",
        "Provide endpoint support and help desk services.",
        "541519",
        set_aside="Service-Disabled Veteran-Owned Small Business Set-Aside",
        code="SDVOSB",
    )
    opp = normalize_opportunity(record, profiles)
    score = OpportunityScorer(profiles, settings_tmp).score(opp)

    assert score.recommendation == "DISQUALIFIED"
    assert score.overall_score <= 29
    assert score.eligibility_status.startswith("ineligible")


def test_small_business_set_aside_is_eligible(settings_tmp):
    profiles = ProfileStore(settings_tmp.root / "config")
    opp = normalize_opportunity(
        _record("Workflow Automation", "Workflow automation and dashboard development.", "541511"),
        profiles,
    )
    score = OpportunityScorer(profiles, settings_tmp).score(opp)

    assert score.eligibility_status == "eligible_small_business"
    assert score.recommendation in ACTIONABLE_RECOMMENDATIONS
