from pathlib import Path
import unicodedata
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from typing import Annotated

ROOT = Path(__file__).resolve().parents[3]
CONTRACTS = ROOT / "contracts"
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Code = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]*$")]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Skill(Contract):
    skill_id: Code
    name: Text
    category: Code
    aliases: list[Text]


class Dictionary(Contract):
    version: Text
    skills: list[Skill] = Field(min_length=1)


def normalize(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def build_index(data: Dictionary) -> dict[str, str]:
    identifiers, index = set(), {}
    for skill in data.skills:
        if skill.skill_id in identifiers:
            raise ValueError(f"Trùng mã {skill.skill_id}")
        identifiers.add(skill.skill_id)
        for alias in [skill.skill_id, skill.name, *skill.aliases]:
            key = normalize(alias)
            if index.setdefault(key, skill.skill_id) != skill.skill_id:
                raise ValueError(f"Bí danh bị trùng giữa hai kỹ năng: {alias}")
    return index


CATALOG = Dictionary.model_validate_json((CONTRACTS / "skills.json").read_bytes())
INDEX = build_index(CATALOG)
NAMES = {s.skill_id: s.name for s in CATALOG.skills}


def resolve(value: str) -> str | None:
    # Nhận cụm từ đã tách, không dò chuỗi con trong toàn bộ CV.
    return INDEX.get(normalize(value))


def require_skill(code: str) -> str:
    if code not in NAMES:
        raise ValueError(f"Mã kỹ năng chưa có trong từ điển: {code}")
    return code


def unique(values):
    if len(values) != len(set(values)):
        raise ValueError("Không được lặp mã trong cùng danh sách")
    return values
