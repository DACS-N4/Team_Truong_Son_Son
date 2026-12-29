import json
import os
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from pydantic import ValidationError
from jsonschema import Draft202012Validator
from app.main import app
from app.cv.models import CV
from app.jobs.models import JD
from app.matching.service import compare, Request, Analysis
from app.shared.catalog import CONTRACTS, CATALOG, Dictionary, build_index, resolve
from app.shared.store import Store


def read(name):
    return json.loads((CONTRACTS / name).read_text(encoding="utf-8"))


class Contracts(unittest.TestCase):
    def setUp(self):
        with patch.dict(os.environ, CAREERLENS_DEMO_DB=""):
            self.store = Store()
        self.cv = self.store.cvs["cv01_v1"]
        self.job = self.store.jobs["jd01_v1"]

    def test_openapi(self):
        self.assertEqual(app.openapi(), read("openapi.json"))

    def test_schemas_and_examples(self):
        for model, records in [
            (CV, self.store.cvs.values()), (JD, self.store.jobs.values()),
            (Dictionary, [CATALOG]), (Request, [Request(**read("examples/request.json"))]),
            (Analysis, [Analysis(**read("examples/analysis.json"))])
        ]:
            schema = read("schemas/" + model.__name__ + ".schema.json")
            self.assertEqual(schema, model.model_json_schema())
            checker = Draft202012Validator(schema)
            for row in records:
                checker.validate(row.model_dump())

    def test_aliases(self):
        self.assertEqual(resolve("  NodeJS "), resolve("Node.js"))
        self.assertEqual(resolve("LẬP  TRÌNH hướng đối tượng"), "oop")
        self.assertNotEqual(resolve("Java"), resolve("JavaScript"))
        self.assertNotEqual(resolve("C#"), resolve("C++"))
        self.assertIsNone(resolve("JavaScript developer"))

    def test_collision(self):
        d = CATALOG.model_copy(deep=True)
        d.skills[0].aliases.append(d.skills[1].name)
        with self.assertRaises(ValueError):
            build_index(d)

    def test_wrong_codes(self):
        data = self.cv.model_dump()
        data["evidence"][0]["skill_id"] = "typo_java"
        with self.assertRaises(ValidationError):
            CV(**data)
        data = self.job.model_dump()
        data["requirements"][0]["any_of"] = ["JavaScript"]
        with self.assertRaises(ValidationError):
            JD(**data)

    def test_conflict(self):
        with self.assertRaises(ValidationError):
            CV(**{**self.cv.model_dump(), "confirmed_missing": ["java"]})

    def test_duplicate(self):
        data = self.job.model_dump()
        data["requirements"].append(data["requirements"][0])
        with self.assertRaises(ValidationError):
            JD(**data)

    def test_reference(self):
        r = compare(self.cv, self.job, "sample-01")
        self.assertEqual(r.model_dump(), read("examples/analysis.json"))
        self.assertEqual((r.required_met, r.required_total, r.required_coverage_pct), (3, 4, 75))
        self.assertEqual(r.experience_gap_months, 6)
        self.assertEqual([i.status for i in r.items], ["met"]*3 + ["unknown", "unknown", "excluded"])

    def test_or(self):
        cv = self.store.cvs["cv02_v1"]
        cv.confirmed_missing = ["java"]
        self.assertEqual(compare(cv, self.job, "a").items[0].status, "unknown")
        cv.confirmed_missing.append("kotlin")
        self.assertEqual(compare(cv, self.job, "b").items[0].status, "missing")

    def test_self_report_and_unknown_experience(self):
        r = compare(self.store.cvs["cv02_v1"], self.store.jobs["jd04_v1"], "a")
        self.assertEqual(r.items[1].status, "unknown")
        self.assertIsNone(r.experience_gap_months)

    def test_no_required(self):
        self.job.requirements = self.job.requirements[-2:]
        self.assertIsNone(compare(self.cv, self.job, "a").required_coverage_pct)

    def test_all_pairs(self):
        with TestClient(app) as client:
            for path in ["cvs", "jobs", "skills"]:
                self.assertEqual(client.get("/api/v1/" + path).status_code, 200)
            for cv in self.store.cvs:
                for jd in self.store.jobs:
                    data = {"cv_version_id": cv, "jd_version_id": jd}
                    response = client.post("/api/v1/analyses", json=data)
                    self.assertEqual(response.status_code, 201)
                    result = response.json()
                    ref = client.get("/api/v1/analyses/" + result["analysis_id"])
                    self.assertEqual(result, ref.json())
                    self.assertEqual(len(result["items"]), len(self.store.jobs[jd].requirements))

    def test_errors(self):
        with TestClient(app) as c:
            url = "/api/v1/analyses"
            self.assertEqual(c.post(url, json={}).status_code, 422)
            self.assertEqual(c.post(url, json={"cv_version_id":"bad","jd_version_id":"x"}).status_code, 404)
            self.assertEqual(c.get(url + "/not-found").status_code, 404)
