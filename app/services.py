from __future__ import annotations

from collections import defaultdict
from uuid import UUID, uuid4

from app.models import (
    ConfidenceLevel,
    GenerateResponse,
    InputPayload,
    InterviewAnswer,
    ModelArtifact,
    PlanPreview,
    Project,
    ProjectCreate,
)


class InMemoryStore:
    def __init__(self) -> None:
        self.projects: dict[UUID, Project] = {}
        self.inputs: dict[UUID, list[InputPayload]] = defaultdict(list)
        self.interviews: dict[UUID, InterviewAnswer] = {}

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
                file_name=f"{project_id}-v1.{ext}",
                file_format=ext,
                content_preview=(
                    "Placeholder artifact: replace with CAD kernel output and slicer profile packaging."
                ),
            )
            for ext in ("stl", "3mf")
        ]

        return GenerateResponse(
            project_id=project_id,
            quality=quality,
            artifacts=artifacts,
            material_recommendation=material,
            notes=notes,
        )

    def _assert_project(self, project_id: UUID) -> None:
        if project_id not in self.projects:
            raise KeyError(f"Unknown project id: {project_id}")


store = InMemoryStore()
