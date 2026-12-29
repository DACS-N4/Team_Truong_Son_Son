from typing import Literal
from pydantic import Field, field_validator
from app.shared.catalog import Code, Contract, Text, unique, require_skill


class Requirement(Contract):
    requirement_id: Text
    kind: Literal["required", "preferred", "excluded"]
    any_of: list[Code] = Field(min_length=1)
    quote: Text

    @field_validator("any_of")
    @classmethod
    def codes(cls, values):
        return unique([require_skill(v) for v in values])


class JD(Contract):
    schema_version: Literal["1.0"]
    jd_version_id: Text
    title: Text
    min_experience_months: int | None = Field(ge=0)
    requirements: list[Requirement] = Field(min_length=1)

    @field_validator("requirements")
    @classmethod
    def groups(cls, rows):
        unique([row.requirement_id for row in rows])
        unique([tuple(sorted(row.any_of)) for row in rows])
        return rows
