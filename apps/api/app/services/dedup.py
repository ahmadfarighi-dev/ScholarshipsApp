import hashlib
import re
from dataclasses import dataclass
from datetime import date
from urllib.parse import urlparse

from rapidfuzz import fuzz

from app.models.enums import GradeEligibility


_PUNCT_RE = re.compile(r"[^\w\s]+", re.UNICODE)
_WS_RE = re.compile(r"\s+")


def normalize_text(value: str | None) -> str:
    if not value:
        return ""
    s = value.strip().lower()
    s = _PUNCT_RE.sub(" ", s)
    s = _WS_RE.sub(" ", s).strip()
    return s


def normalize_sponsor(value: str | None) -> str:
    s = normalize_text(value)
    # light canonicalization
    s = s.replace("incorporated", "inc").replace("corporation", "corp").replace("company", "co")
    s = _WS_RE.sub(" ", s).strip()
    return s


def url_domain(url: str | None) -> str:
    if not url:
        return ""
    try:
        return urlparse(url).netloc.lower()
    except Exception:
        return ""


def fingerprint(*, name: str, sponsor: str | None, deadline: date | None, award_amount: int | None) -> str:
    n_name = normalize_text(name)
    n_sponsor = normalize_sponsor(sponsor)
    d = deadline.isoformat() if deadline else ""
    a = str(award_amount or "")
    raw = f"{n_name}|{n_sponsor}|{d}|{a}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def is_fuzzy_duplicate(
    *,
    a_name: str,
    a_sponsor: str | None,
    a_deadline: date | None,
    a_url: str | None,
    b_name: str,
    b_sponsor: str | None,
    b_deadline: date | None,
    b_url: str | None,
) -> bool:
    name_sim = fuzz.ratio(normalize_text(a_name), normalize_text(b_name))
    if name_sim < 90:
        return False

    sponsor_match = normalize_sponsor(a_sponsor) and normalize_sponsor(a_sponsor) == normalize_sponsor(b_sponsor)
    domain_match = url_domain(a_url) and url_domain(a_url) == url_domain(b_url)
    if not (sponsor_match or domain_match):
        return False

    if a_deadline and b_deadline:
        if abs((a_deadline - b_deadline).days) > 3:
            return False

    return True


@dataclass(frozen=True)
class MergeResult:
    deadline: date | None
    states_allowed: list[str]
    majors_allowed: list[str]
    grade_eligibility: GradeEligibility
    grade_eligibility_missing: bool
    merit_based: bool | None
    need_based: bool | None
    test_optional: bool | None
    test_required: bool | None


def merge_scholarship_fields(
    *,
    existing_deadline: date | None,
    new_deadline: date | None,
    existing_states: list[str] | None,
    new_states: list[str] | None,
    existing_majors: list[str] | None,
    new_majors: list[str] | None,
    existing_grade: GradeEligibility,
    new_grade: GradeEligibility,
    existing_merit: bool | None,
    new_merit: bool | None,
    existing_need: bool | None,
    new_need: bool | None,
    existing_test_optional: bool | None,
    new_test_optional: bool | None,
    existing_test_required: bool | None,
    new_test_required: bool | None,
) -> MergeResult:
    # Preserve earliest deadline if both present
    deadline = min([d for d in [existing_deadline, new_deadline] if d], default=None)

    def _merge_list(a: list[str] | None, b: list[str] | None) -> list[str]:
        merged = {x.strip() for x in (a or []) if x and x.strip()}
        merged |= {x.strip() for x in (b or []) if x and x.strip()}
        return sorted(merged)

    states_allowed = _merge_list(existing_states, new_states)
    majors_allowed = _merge_list(existing_majors, new_majors)

    # Prefer known grade eligibility over unknown
    grade_eligibility = existing_grade
    if existing_grade == GradeEligibility.unknown and new_grade != GradeEligibility.unknown:
        grade_eligibility = new_grade
    elif existing_grade != GradeEligibility.unknown and new_grade != GradeEligibility.unknown and existing_grade != new_grade:
        # conflicting signals -> conservatively mark unknown
        grade_eligibility = GradeEligibility.unknown

    grade_missing = grade_eligibility == GradeEligibility.unknown

    def _pick(existing: bool | None, new: bool | None) -> bool | None:
        return existing if existing is not None else new

    return MergeResult(
        deadline=deadline,
        states_allowed=states_allowed,
        majors_allowed=majors_allowed,
        grade_eligibility=grade_eligibility,
        grade_eligibility_missing=grade_missing,
        merit_based=_pick(existing_merit, new_merit),
        need_based=_pick(existing_need, new_need),
        test_optional=_pick(existing_test_optional, new_test_optional),
        test_required=_pick(existing_test_required, new_test_required),
    )
