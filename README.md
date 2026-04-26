# auto3Dmm

`auto3Dmm` is an MVP API for an **Automatic 3D Model Maker** workflow that turns mixed inputs into printable model artifacts (`.stl`, `.3mf`) with a best-effort, prototype-first loop.

## What is implemented now
- Create one project per object.
- Add mixed inputs (images, PDFs, dimensions, websites, text).
- Add interview context (`where_it_goes`, `what_it_does`, critical surfaces).
- Preview generation confidence and targeted follow-up questions.
- Generate placeholder `.stl`/`.3mf` artifacts with prototype/final mode notes and a filament recommendation.

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

Open API docs at `http://127.0.0.1:8000/docs`.

## Key endpoints
- `POST /projects`
- `POST /projects/{project_id}/inputs`
- `POST /projects/{project_id}/interview`
- `GET /projects/{project_id}/preview`
- `POST /projects/{project_id}/generate`

## Notes
This is scaffolding for workflow validation. CAD kernel integration, real mesh generation, and slicer automation are intentionally stubbed for the next iteration.
