from __future__ import annotations

from uuid import UUID

from fastapi import FastAPI, HTTPException

from app.models import (
    GenerateRequest,
    GenerateResponse,
    InputPayload,
    InterviewAnswer,
    PlanPreview,
    Project,
    ProjectCreate,
    TweakRequest,
    TweakResponse,
)
from app.services import store

app = FastAPI(title="auto3Dmm API", version="0.2.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/projects", response_model=Project)
def create_project(payload: ProjectCreate) -> Project:
    return store.create_project(payload)


@app.post("/projects/{project_id}/inputs", response_model=InputPayload)
def add_input(project_id: UUID, payload: InputPayload) -> InputPayload:
    try:
        return store.add_input(project_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/projects/{project_id}/interview", response_model=InterviewAnswer)
def add_interview(project_id: UUID, payload: InterviewAnswer) -> InterviewAnswer:
    try:
        return store.add_interview(project_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/projects/{project_id}/preview", response_model=PlanPreview)
def preview(project_id: UUID) -> PlanPreview:
    try:
        return store.preview_plan(project_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/projects/{project_id}/generate", response_model=GenerateResponse)
def generate(project_id: UUID, payload: GenerateRequest) -> GenerateResponse:
    try:
        return store.generate(project_id, payload.quality)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/projects/{project_id}/tweak", response_model=TweakResponse)
def tweak(project_id: UUID, payload: TweakRequest) -> TweakResponse:
    try:
        return store.suggest_tweaks(project_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
