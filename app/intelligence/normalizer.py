from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, Iterable, List

from ..models import NormalizedOpportunity
from .profiles import ProfileStore


def stable_hash(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=True, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _first(*values: Any) -> str:
    for value in values:
        text = _text(value)
        if text:
            return text
    return ""


def _list(value: Any) -> List[Any]:
    if isinstance(value, list):
        return value
    if value in (None, ""):
        return []
    return [value]


def _place_of_performance(record: Dict[str, Any]) -> Dict[str, Any]:
    pop = record.get("placeOfPerformance") or {}
    if not isinstance(pop, dict):
        return {}
    state = pop.get("state") if isinstance(pop.get("state"), dict) else {}
    country = pop.get("country") if isinstance(pop.get("country"), dict) else {}
    return {
        "city": _first(pop.get("city", {}).get("name") if isinstance(pop.get("city"), dict) else pop.get("city")),
        "state": _first(state.get("code"), state.get("name")),
        "country": _first(country.get("code"), country.get("name")),
        "zip": _first(pop.get("zip")),
        "raw": pop,
    }


def _contacts(record: Dict[str, Any]) -> List[Dict[str, Any]]:
    contacts = []
    for contact in _list(record.get("pointOfContact")):
        if not isinstance(contact, dict):
            continue
        contacts.append(
            {
                "type": _text(contact.get("type")),
                "full_name": _first(contact.get("fullName"), contact.get("name")),
                "email": _text(contact.get("email")),
                "phone": _text(contact.get("phone")),
                "title": _text(contact.get("title")),
            }
        )
    return contacts


def _resources(record: Dict[str, Any]) -> List[Dict[str, Any]]:
    resources = []
    for key in ("resourceLinks", "additionalInfoLink", "links"):
        for item in _list(record.get(key)):
            if isinstance(item, dict):
                resources.append({"name": _first(item.get("name"), item.get("title"), item.get("rel")), "url": _first(item.get("url"), item.get("href"))})
            elif item:
                resources.append({"name": key, "url": _text(item)})
    return sorted(resources, key=lambda item: (item.get("url", ""), item.get("name", "")))


def _attachments(record: Dict[str, Any]) -> List[Dict[str, Any]]:
    attachments = []
    for key in ("attachments", "resourceLinks"):
        for item in _list(record.get(key)):
            if isinstance(item, dict):
                attachments.append(
                    {
                        "name": _first(item.get("name"), item.get("title")),
                        "url": _first(item.get("url"), item.get("href")),
                        "type": _text(item.get("type")),
                    }
                )
    return sorted(attachments, key=lambda item: (item.get("url", ""), item.get("name", "")))


def normalize_opportunity(record: Dict[str, Any], profiles: ProfileStore) -> NormalizedOpportunity:
    notice_id = _first(record.get("noticeId"), record.get("notice_id"), record.get("id"))
    solicitation_number = _first(record.get("solicitationNumber"), record.get("solicitation_number"))
    title = _first(record.get("title"), "Untitled")
    agency = _first(record.get("department"), record.get("agency"), record.get("organizationName"))
    sub_agency = _first(record.get("subTier"), record.get("subAgency"), record.get("sub_tier"))
    office = _first(record.get("office"), record.get("officeAddress", {}).get("zipcode") if isinstance(record.get("officeAddress"), dict) else "")
    notice_type = _first(record.get("type"), record.get("noticeType"), record.get("typeDescription"))
    posted_date = _first(record.get("postedDate"), record.get("posted_date"))
    response_deadline = _first(record.get("responseDeadLine"), record.get("responseDeadline"), record.get("response_deadline"))
    archive_date = _first(record.get("archiveDate"), record.get("archive_date"))
    naics = _first(record.get("naicsCode"), record.get("naics"))
    psc = _first(record.get("classificationCode"), record.get("psc"), record.get("productServiceCode"))
    set_aside_code = _first(record.get("typeOfSetAside"), record.get("setAsideCode"))
    set_aside_description = _first(record.get("typeOfSetAsideDescription"), record.get("setAsideDescription"))
    description = _first(record.get("description"), record.get("fullParentPathName"), record.get("title"))
    sam_link = _first(record.get("uiLink"), record.get("samLink"), record.get("url"))
    active_state = "active" if str(record.get("active", "true")).lower() != "false" else "inactive"

    fallback_key = stable_hash(
        {
            "solicitation_number": solicitation_number,
            "title": title,
            "agency": agency,
            "posted_date": posted_date,
            "naics": naics,
        }
    )
    if not notice_id:
        notice_id = f"fallback-{fallback_key[:24]}"

    profile = profiles.profile_for_naics(naics)
    capability_lane = profile.get("capability_lane", "")
    place = _place_of_performance(record)
    contacts = _contacts(record)
    resources = _resources(record)
    attachments = _attachments(record)
    safe_snapshot = {
        key: value
        for key, value in record.items()
        if key.lower() not in {"api_key", "apikey", "authorization"}
    }
    normalized_content = {
        "solicitation_number": solicitation_number,
        "title": title,
        "description": description,
        "agency": agency,
        "sub_agency": sub_agency,
        "office": office,
        "notice_type": notice_type,
        "posted_date": posted_date,
        "response_deadline": response_deadline,
        "archive_date": archive_date,
        "naics": naics,
        "psc": psc,
        "set_aside_code": set_aside_code,
        "set_aside_description": set_aside_description,
        "place_of_performance": place,
        "contacts": contacts,
        "sam_link": sam_link,
        "resource_links": resources,
        "attachment_metadata": attachments,
        "active_state": active_state,
    }
    return NormalizedOpportunity(
        notice_id=notice_id,
        fallback_key=fallback_key,
        solicitation_number=solicitation_number,
        title=title,
        description=description,
        agency=agency,
        sub_agency=sub_agency,
        office=office,
        notice_type=notice_type,
        posted_date=posted_date,
        response_deadline=response_deadline,
        archive_date=archive_date,
        naics=naics,
        psc=psc,
        set_aside_code=set_aside_code,
        set_aside_description=set_aside_description,
        place_of_performance=place,
        contacts=contacts,
        sam_link=sam_link,
        resource_links=resources,
        attachment_metadata=attachments,
        active_state=active_state,
        source_payload_hash=stable_hash(safe_snapshot),
        normalized_content_hash=stable_hash(normalized_content),
        source_snapshot=safe_snapshot,
        capability_lane=capability_lane,
    )
