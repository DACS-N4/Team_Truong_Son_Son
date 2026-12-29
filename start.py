"""Khởi động bản demo cục bộ từ thư mục đã giải nén."""
from pathlib import Path
import shutil
import subprocess
import os
import sys
import venv

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "frontend"
BACK = ROOT / "backend"
VENV = ROOT / ".venv"
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def run(*args, cwd=ROOT):
    subprocess.run(list(map(str, args)), cwd=cwd, check=True)


def main():
    if sys.version_info < (3, 12):
        raise SystemExit("Can Python 3.12 tro len. Nhom de xuat Python 3.12.")
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm:
        raise SystemExit("Can cai Node.js 24 kem npm, sau do mo lai Terminal.")
    if not PY.exists():
        venv.create(VENV, with_pip=True)
    run(PY, "-m", "pip", "install", "-r", "requirements.txt", cwd=BACK)
    run(npm, "ci", "--no-audit", "--no-fund", cwd=WEB)
    run(npm, "run", "build", cwd=WEB)
    if not os.environ.get("CAREERLENS_DEMO_DB"):
        run(PY, "-m", "unittest", "discover", "-s", "tests", cwd=BACK)
    if "--check" not in sys.argv:
        print("CareerLens: http://127.0.0.1:8000  |  Ctrl+C de dung", flush=True)
        run(PY, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000", cwd=BACK)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode)
