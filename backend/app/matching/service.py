from typing import Literal
from app.cv.models import CV, Evidence
from app.jobs.models import JD, Requirement
from app.shared.catalog import CATALOG, Contract, Text

RULES = "1.0"


class Request(Contract):
    cv_version_id: Text
    jd_version_id: Text


class Item(Requirement):
    status: Literal["met", "missing", "unknown", "excluded"]
    reason: Text
    evidence: list[Evidence]


class Analysis(Request):
    schema_version: Literal["1.0"]
    analysis_id: Text
    dictionary_version: Text
    rules_version: Text
    required_met: int
    required_total: int
    required_coverage_pct: float | None
    experience_gap_months: int | None
    items: list[Item]


def compare(cv: CV, job: JD, analysis_id: str) -> Analysis:
    items = []
    for r in job.requirements:
        candidates = [e for e in cv.evidence if e.skill_id in r.any_of]
        verified = [e for e in candidates if e.confirmed and e.source != "self_report"]
        if r.kind == "excluded":
            status, reason = "excluded", "JD ghi rõ không bắt buộc. Bỏ qua khi tính tỷ lệ."
        elif verified:
            status, reason = "met", "Có dẫn chứng đã được ứng viên xác nhận."
        elif set(r.any_of).issubset(cv.confirmed_missing):
            status, reason = "missing", "Ứng viên xác nhận chưa có kỹ năng phù hợp."
        elif candidates:
            status, reason = "unknown", "Cần xác nhận hoặc bổ sung ví dụ thực hành."
        else:
            status, reason = "unknown", "Hồ sơ chưa đủ thông tin. Cần hỏi lại ứng viên."
        items.append(Item(**r.model_dump(), status=status, reason=reason, evidence=verified or candidates))

    required = [i for i in items if i.kind == "required"]
    count = sum(i.status == "met" for i in required)
    gap = None
    if job.min_experience_months is not None and cv.experience_months is not None:
        gap = max(0, job.min_experience_months - cv.experience_months)
    return Analysis(
        schema_version="1.0", analysis_id=analysis_id, cv_version_id=cv.cv_version_id,
        jd_version_id=job.jd_version_id, dictionary_version=CATALOG.version, rules_version=RULES,
        required_met=count, required_total=len(required),
        required_coverage_pct=round(100 * count / len(required), 1) if required else None,
        experience_gap_months=gap, items=items,
    )
