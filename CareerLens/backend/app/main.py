from contextlib import asynccontextmanager
from fastapi import FastAPI, APIRouter
from fastapi.staticfiles import StaticFiles
from app.cv.models import CV
from app.jobs.models import JD
from app.matching.service import Request, Analysis
from app.shared.catalog import CATALOG, Dictionary, ROOT
from app.shared.store import Store


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.store = Store()
    yield


app = FastAPI(title="CareerLens • Dữ liệu giả lập", version="1.0", lifespan=lifespan)
api = APIRouter(prefix="/api/v1")


@api.get("/skills", tags=["Chung"])
def skills() -> Dictionary:
    return CATALOG


@api.get("/cvs", tags=["TV1"])
def profiles() -> list[CV]:
    return list(app.state.store.cvs.values())


@api.get("/jobs", tags=["TV2"])
def jobs() -> list[JD]:
    return list(app.state.store.jobs.values())


@api.post("/analyses", tags=["TV3"], status_code=201)
def analyse(body: Request) -> Analysis:
    return app.state.store.run(body)


@api.get("/analyses/{analysis_id}", tags=["TV3"])
def result(analysis_id: str) -> Analysis:
    return app.state.store.get(analysis_id)


app.include_router(api)
web = ROOT / "frontend/dist"
if (web / "index.html").exists():
    app.mount("/", StaticFiles(directory=web, html=True), name="web")
