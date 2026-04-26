from __future__ import annotations

from collections import defaultdict
from uuid import UUID, uuid4

from app.models import (
    ConfidenceLevel,
    FitAssessment,
    GenerateResponse,
    InputPayload,
    InterviewAnswer,
    ModelArtifact,
    PlanPreview,
    Project,
    ProjectCreate,
    TweakRequest,
    TweakResponse,
    TweakSuggestion,
)


class InMemoryStore:
    def __init__(self) -> None:
        self.projects: dict[UUID, Project] = {}
        self.inputs: dict[UUID, list[InputPayload]] = defaultdict(list)
        self.interviews: dict[UUID, InterviewAnswer] = {}
        self.latest_version: dict[UUID, int] = defaultdict(int)

    def create_project(self, payload: ProjectCreate) -> Project:
        project = Project(id=uuid4(), **payload.model_dump())
        self.projects[project.id] = project
        return project

    def add_input(self, project_id: UUID, payload: InputPayload) -> InputPayload:
        self._assert_project(project_id)
        self.inputs[project_id].append(payload)
        return payload

    def add_interview(self, project_id: UUID, payload: InterviewAnswer) -> InterviewAnswer:
        self._assert_project(project_id)
        self.interviews[project_id] = payload
        return payload

    def preview_plan(self, project_id: UUID) -> PlanPreview:
        self._assert_project(project_id)
        project_inputs = self.inputs[project_id]
        image_count = sum(1 for item in project_inputs if item.input_type.value == "image")
        has_dimensions = any(item.input_type.value == "dimensions" for item in project_inputs)
        has_function_context = project_id in self.interviews

        confidence_score = 0
        confidence_score += 2 if image_count >= 4 else 1 if image_count > 0 else 0
        confidence_score += 1 if has_dimensions else 0
        confidence_score += 1 if has_function_context else 0

        if confidence_score >= 4:
            confidence = ConfidenceLevel.high
        elif confidence_score >= 2:
            confidence = ConfidenceLevel.medium
        else:
            confidence = ConfidenceLevel.low

        assumptions = [
            "Generate a first-pass parametric shell and preserve adjustable dimensions.",
            "Prioritize printability over cosmetic detail in prototype mode.",
        ]

        follow_up_questions: list[str] = []
        if image_count < 3:
            follow_up_questions.append("Can you upload a few more side-angle photos?")
        if not has_dimensions:
            follow_up_questions.append("Please add one known measurement (width, hole diameter, or height).")
        if not has_function_context:
            follow_up_questions.append("Where does this part go, and what does it do?")

        return PlanPreview(
            project_id=project_id,
            confidence=confidence,
            needs_more_images=image_count < 3,
            assumptions=assumptions,
            follow_up_questions=follow_up_questions,
        )

    def generate(self, project_id: UUID, quality: str) -> GenerateResponse:
        self._assert_project(project_id)
        preview = self.preview_plan(project_id)
        version = self.latest_version[project_id] + 1
        self.latest_version[project_id] = version

        notes = [
            "Best-effort generation enabled: model created even if signal is incomplete.",
            f"Confidence at generation time: {preview.confidence.value}.",
        ]
        if quality == "prototype":
            notes.append("Prototype mode: favor faster print settings and stronger default walls.")
            material = "PLA (primary), PETG (backup)"
        else:
            notes.append("Final mode: tighten tolerances after fit-check loop.")
            material = "PETG (primary), PLA (backup)"

        artifacts = [
            ModelArtifact(
                file_name=f"{project_id}-v{version}.{ext}",
                file_format=ext,
                content_preview=(
                    "Placeholder artifact: replace with CAD kernel output and slicer profile packaging."
                ),
            )
            for ext in ("stl", "3mf")
        ]

        return GenerateResponse(
            project_id=project_id,
            version=version,
            quality=quality,
            artifacts=artifacts,
            material_recommendation=material,
            notes=notes,
        )

    def suggest_tweaks(self, project_id: UUID, payload: TweakRequest) -> TweakResponse:
        self._assert_project(project_id)
        self._assert_version(project_id, payload.previous_version)
        suggestions = self._suggestions_for_fit(payload.fit_assessment)
        recommended_quality = "prototype" if payload.fit_assessment != FitAssessment.passed else "final"
        next_version = payload.previous_version + 1

        return TweakResponse(
            project_id=project_id,
            based_on_version=payload.previous_version,
            next_version=next_version,
            suggestions=suggestions,
            recommended_quality=recommended_quality,
        )

    def _suggestions_for_fit(self, fit: FitAssessment) -> list[TweakSuggestion]:
        mapping: dict[FitAssessment, list[TweakSuggestion]] = {
            FitAssessment.too_tight: [
                TweakSuggestion(
                    parameter="clearance_offset",
                    delta="+0.20 mm",
                    rationale="Increase mating gap for easier fit without changing outer envelope.",
                )
            ],
            FitAssessment.too_loose: [
                TweakSuggestion(
                    parameter="clearance_offset",
                    delta="-0.15 mm",
                    rationale="Reduce play and improve retention at contact surfaces.",
                )
            ],
            FitAssessment.too_short: [
                TweakSuggestion(
                    parameter="length",
                    delta="+1.00 mm",
                    rationale="Compensate for under-travel and improve engagement depth.",
                )
            ],
            FitAssessment.too_long: [
                TweakSuggestion(
                    parameter="length",
                    delta="-1.00 mm",
                    rationale="Prevent overhang collisions in installed position.",
                )
            ],
            FitAssessment.brittle: [
                TweakSuggestion(
                    parameter="wall_thickness",
                    delta="+0.80 mm",
                    rationale="Improve section strength at failure-prone regions.",
                ),
                TweakSuggestion(
                    parameter="material",
                    delta="PLA -> PETG",
                    rationale="Increase impact resistance for repeated loading.",
                ),
            ],
            FitAssessment.warping: [
                TweakSuggestion(
                    parameter="material",
                    delta="ABS -> PETG",
                    rationale="Lower warping tendency while preserving moderate durability.",
                ),
                TweakSuggestion(
                    parameter="brim",
                    delta="Enable 5 mm brim",
                    rationale="Increase first-layer adhesion and reduce corner lift.",
                ),
            ],
            FitAssessment.passed: [
                TweakSuggestion(
                    parameter="quality_profile",
                    delta="prototype -> final",
                    rationale="Fit is confirmed; move to refinement and surface quality.",
                )
            ],
        }
        return mapping[fit]

    def _assert_project(self, project_id: UUID) -> None:
        if project_id not in self.projects:
            raise KeyError(f"Unknown project id: {project_id}")

    def _assert_version(self, project_id: UUID, previous_version: int) -> None:
        latest = self.latest_version[project_id]
        if latest == 0:
            raise ValueError("No generated versions exist yet. Generate a model before requesting tweaks.")
        if previous_version > latest:
            raise ValueError(f"Version v{previous_version} not found. Latest available is v{latest}.")


store = InMemoryStore()
