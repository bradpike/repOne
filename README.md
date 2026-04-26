# auto3Dmm

`auto3Dmm` is an MVP API for an **Automatic 3D Model Maker** workflow that turns mixed inputs into printable model artifacts (`.stl`, `.3mf`) with a best-effort, prototype-first loop.

## What is implemented now
- Create one project per object.
- Add mixed inputs (images, PDFs, dimensions, websites, text).
- Add interview context (`where_it_goes`, `what_it_does`, critical surfaces).
- Preview generation confidence and targeted follow-up questions.
- Generate versioned placeholder `.stl`/`.3mf` artifacts with prototype/final mode notes and filament recommendations.
- Submit post-print fit feedback and receive tweak suggestions for the next version.

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

Open API docs at `http://127.0.0.1:8000/docs`.

## One-command setup + smoke test
Run this helper to create the virtualenv, install dependencies, boot the API, and execute a full create → ingest → preview → generate → tweak smoke flow:

```bash
./scripts/run_and_smoke.sh
```

## Key endpoints
- `POST /projects`
- `POST /projects/{project_id}/inputs`
- `POST /projects/{project_id}/interview`
- `GET /projects/{project_id}/preview`
- `POST /projects/{project_id}/generate`
- `POST /projects/{project_id}/tweak`

## Notes
This is scaffolding for workflow validation. CAD kernel integration, real mesh generation, and slicer automation are intentionally stubbed for the next iteration.
