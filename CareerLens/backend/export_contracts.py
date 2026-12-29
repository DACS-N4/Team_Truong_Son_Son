import json
from app.main import app
from app.cv.models import CV
from app.jobs.models import JD
from app.shared.catalog import Dictionary, CONTRACTS
from app.matching.service import Analysis, Request, compare


def write(name, data):
    with (CONTRACTS / name).open("w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    for model in [CV, JD, Dictionary, Analysis, Request]:
        write(f"schemas/{model.__name__}.schema.json", model.model_json_schema())
    write("openapi.json", app.openapi())
    cv = CV.model_validate_json((CONTRACTS / "examples/cv/cv01_v1.json").read_bytes())
    jd = JD.model_validate_json((CONTRACTS / "examples/jd/jd01_v1.json").read_bytes())
    result = compare(cv, jd, "sample-01")
    write("examples/request.json", Request(cv_version_id=cv.cv_version_id, jd_version_id=jd.jd_version_id).model_dump())
    write("examples/analysis.json", result.model_dump())
