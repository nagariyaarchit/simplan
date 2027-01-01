
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.plans import router as plans_router

from backend.database import init_db
from backend.api.assessments import (
    router as assessments_router,
)

from backend.api.study_logs import (
    router as study_logs_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    init_db()
    app.include_router(assessments_router)
    app.include_router(study_logs_router)
    app.include_router(plans_router)

    yield


app = FastAPI(
    title="SimPlan API",
    description="Adaptive academic workload planning",
    version="0.1.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():

    return {
        "application": "SimPlan",
        "version": "0.1.0",
    }


@app.get("/api/health")
def health_check():

    return {
        "status": "ok",
    }
