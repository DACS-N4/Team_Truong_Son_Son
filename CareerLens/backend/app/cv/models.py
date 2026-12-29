from typing import Literal
from pydantic import Field, field_validator, model_validator
from app.shared.catalog import Code, Contract, Text, unique, require_skill


class Evidence(Contract):
    evidence_id: Text
    skill_id: Code
    source: Literal["project", "work", "education", "self_report"]
    quote: Text
    confirmed: bool
    _valid = field_validator("skill_id")(require_skill)


class CV(Contract):
    schema_version: Literal["1.0"]
    cv_version_id: Text
    label: Text
    experience_months: int | None = Field(ge=0)
    evidence: list[Evidence]
    confirmed_missing: list[Code]

    @model_validator(mode="after")
    def validate_evidence(self):
        unique([e.evidence_id for e in self.evidence])
        unique(self.confirmed_missing)
        for code in self.confirmed_missing:
            require_skill(code)
        if set(self.confirmed_missing) & {e.skill_id for e in self.evidence if e.confirmed}:
            raise ValueError("Kỹ năng vừa được xác nhận có vừa được xác nhận thiếu")
        return self
