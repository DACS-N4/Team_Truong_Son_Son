-- Chỉ dùng cho dữ liệu giả, tách khỏi bảng của ứng dụng thật.
CREATE SCHEMA IF NOT EXISTS careerlens_demo;
CREATE TABLE IF NOT EXISTS careerlens_demo.cv_versions (
    id text PRIMARY KEY, body jsonb NOT NULL CHECK (body->>'cv_version_id' = id)
);
CREATE TABLE IF NOT EXISTS careerlens_demo.job_versions (
    id text PRIMARY KEY, body jsonb NOT NULL CHECK (body->>'jd_version_id' = id)
);
CREATE TABLE IF NOT EXISTS careerlens_demo.analyses (
    id text PRIMARY KEY,
    cv_id text NOT NULL REFERENCES careerlens_demo.cv_versions(id),
    jd_id text NOT NULL REFERENCES careerlens_demo.job_versions(id),
    created_at timestamptz NOT NULL DEFAULT now(),
    body jsonb NOT NULL CHECK (body->>'analysis_id' = id)
);
