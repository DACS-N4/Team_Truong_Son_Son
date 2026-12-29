import os
from uuid import uuid4
from fastapi import HTTPException
from app.shared.catalog import ROOT, CONTRACTS
from app.cv.models import CV
from app.jobs.models import JD
from app.matching.service import Analysis, Request, compare


def fixtures(folder, model, field):
    data = {}
    for path in sorted((CONTRACTS / "examples" / folder).glob("*.json")):
        record = model.model_validate_json(path.read_bytes())
        key = getattr(record, field)
        if key in data:
            raise ValueError(f"Trùng phiên bản {key}")
        data[key] = record
    if not data:
        raise ValueError(f"Thiếu dữ liệu mẫu {folder}")
    return data


class Store:
    """Hai chế độ cho lớp học. Mỗi lần đọc chỉ cho phép bộ mẫu đã kiểm tra."""
    def __init__(self):
        self.cvs = fixtures("cv", CV, "cv_version_id")
        self.jobs = fixtures("jd", JD, "jd_version_id")
        self.results = {}
        self.url = os.getenv("CAREERLENS_DEMO_DB")
        if self.url:
            self.seed()

    def connect(self):
        import psycopg
        return psycopg.connect(self.url, connect_timeout=5)

    def seed(self):
        from psycopg.types.json import Jsonb
        with self.connect() as db:
            db.execute((ROOT / "database/001_demo.sql").read_text(encoding="utf-8"))
            for table, records in [("cv_versions", self.cvs), ("job_versions", self.jobs)]:
                for key, obj in records.items():
                    # table chỉ nhận tên cố định trong mã, mọi giá trị dùng tham số.
                    db.execute(f"INSERT INTO careerlens_demo.{table} VALUES (%s,%s) ON CONFLICT DO NOTHING",
                               (key, Jsonb(obj.model_dump())))
                    saved = db.execute(f"SELECT body FROM careerlens_demo.{table} WHERE id=%s", (key,)).fetchone()[0]
                    if saved != obj.model_dump():
                        raise ValueError(f"{key} đã tồn tại với nội dung khác. Hãy tạo mã phiên bản mới.")

    def run(self, req: Request):
        cv, jd = self.cvs.get(req.cv_version_id), self.jobs.get(req.jd_version_id)
        if cv is None or jd is None:
            raise HTTPException(404, "Không tìm thấy phiên bản CV hoặc JD mẫu.")
        result = compare(cv, jd, str(uuid4()))
        if self.url:
            from psycopg.types.json import Jsonb
            with self.connect() as db:
                db.execute("INSERT INTO careerlens_demo.analyses (id,cv_id,jd_id,body) VALUES (%s,%s,%s,%s)",
                           (result.analysis_id, req.cv_version_id, req.jd_version_id, Jsonb(result.model_dump())))
        else:
            self.results[result.analysis_id] = result
        return result

    def get(self, key):
        if self.url:
            with self.connect() as db:
                row = db.execute("SELECT body FROM careerlens_demo.analyses WHERE id=%s", (key,)).fetchone()
                if row:
                    return Analysis.model_validate(row[0])
        elif key in self.results:
            return self.results[key]
        raise HTTPException(404, "Không tìm thấy lần đối chiếu.")
