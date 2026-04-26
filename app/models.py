from __future__ import annotations

from enum import Enum
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl


class InputType(str, Enum):
    image = "image"
    pdf = "pdf"
    dimensions = "dimensions"
    website = "website"
    text = "text"


class ProjectCreate(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    description: str = Field(default="", max_length=2000)
    target_printer: str = Field(default="Bambu Lab P1S")


class Project(BaseModel):
    id: UUID
    name: str
    description: str
    target_printer: str


class InputPayload(BaseModel):
    input_type: InputType
    content: str = Field(min_length=1, max_length=10000)
    source_url: HttpUrl | None = None


class InterviewAnswer(BaseModel):
    where_it_goes: str = Field(min_length=2, max_length=500)
    what_it_does: str = Field(min_length=2, max_length=500)
    critical_surfaces: str = Field(default="", max_length=500)


class ConfidenceLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class PlanPreview(BaseModel):
    project_id: UUID
    confidence: ConfidenceLevel
    needs_more_images: bool
    assumptions: list[str]
    follow_up_questions: list[str]


class GenerateRequest(BaseModel):
    quality: Literal["prototype", "final"] = "prototype"


class ModelArtifact(BaseModel):
    file_name: str
    file_format: Literal["stl", "3mf"]
    content_preview: str


class GenerateResponse(BaseModel):
    project_id: UUID
    version: int
    quality: str
    artifacts: list[ModelArtifact]
    material_recommendation: str
    notes: list[str]


class FitAssessment(str, Enum):
    too_tight = "too_tight"
    too_loose = "too_loose"
    too_short = "too_short"
    too_long = "too_long"
    brittle = "brittle"
    warping = "warping"
    passed = "passed"


class TweakRequest(BaseModel):
    previous_version: int = Field(ge=1)
    fit_assessment: FitAssessment
    user_notes: str = Field(default="", max_length=1000)


class TweakSuggestion(BaseModel):
    parameter: str
    delta: str
    rationale: str


class TweakResponse(BaseModel):
    project_id: UUID
    based_on_version: int
    next_version: int
    suggestions: list[TweakSuggestion]
    recommended_quality: Literal["prototype", "final"]
