# auto3Dmm — Automatic 3D Model Maker

## 1) Product Vision
Build an app that converts imperfect real-world inputs into usable, printable 3D model files (`.stl`, `.3mf`) without requiring a dedicated 3D scanner.

The product should **prefer trying** over blocking users with rigid requirements.

---

## 2) Primary Outcome
A user can recreate or design a single object (one project = one object), print low-cost prototypes quickly, and iteratively improve fit/function using photos and feedback from each print attempt.

---

## 3) Target User Jobs
1. **Replace a missing part** when no CAD file exists.
2. **Recreate a physical object** from photos + rough measurements.
3. **Prototype fast** with cheap drafts before final print quality.
4. **Iterate fit** (too loose, too tight, too short, etc.) from result photos.

---

## 4) Inputs (Supported)
- Images (highest priority signal)
- PDF files (manuals, dimension sheets, sketches)
- Typed dimensions
- Website URLs (reference parts, product listings, manuals)
- Interview-style text answers about where the part goes and what it does

---

## 5) Image Guidance (Low Friction)
The app should keep rules minimal but clear. Recommended guidance:
- 4–8 photos from different angles
- Include at least one known-size reference object in frame
  - ruler/measuring tape preferred
  - coin, card, battery, or AA battery accepted fallback
- Keep object and reference in same plane when possible
- Avoid heavy blur; use regular room lighting

If guidance is not followed, app should still proceed in “best effort mode.”

---

## 6) End-to-End Workflow
1. **Create Project** (one object)
2. **Collect Inputs** (text, dimensions, files, URLs, images)
3. **Inference + Clarification**
   - infer likely geometry from inputs
   - ask only high-value follow-up questions
4. **Plan Preview**
   - show what app intends to generate
   - confidence + uncertainty callouts
5. **User Decision**
   - Accept / Reject / Add data
6. **Generate Prototype Model**
   - export draft `.stl` and `.3mf`
   - optional printer-ready profile hints
7. **Print + Evaluate**
   - user prints prototype
   - uploads result photos + fit notes
8. **Tweak Loop**
   - app applies parametric adjustments
   - regenerates next version
9. **Complete**
   - final model package + print recommendations

---

## 7) Core Capabilities
### A. Geometry Inference Engine
- Multi-input fusion (images + text + dimensions + references)
- Scale estimation from known reference items
- Shape decomposition (primitives + constraints)
- Uncertainty-aware generation

### B. Clarifying Interview Engine
- Ask questions like:
  - “Where does this part attach?”
  - “What motion/force does it handle?”
  - “Which surfaces must be exact?”
- Prefer short, adaptive prompts over long forms.

### C. Prototype-First Generator
- Fast draft mode:
  - lower infill suggestions
  - thicker safety walls where needed
  - coarse layer options for speed
- Final mode for refined geometry and material tuning

### D. Post-Print Adjustment Engine
- Translate user feedback into editable parameters:
  - hole diameter offset
  - clearance offsets
  - length/width/height deltas
  - snap-fit tension adjustment
- Use uploaded “attempt photos” to suggest likely fixes

---

## 8) Printer Optimization (Initial Focus)
Initial optimization target: **Bambu Lab P1S**.

V1 printer-aware behavior:
- Export Bambu Studio-friendly `.3mf`
- Suggest baseline print profiles by part category
- Surface/bridge/orientation hints
- Supports PLA/PETG/ABS/TPU recommendation logic

---

## 9) Filament Intelligence
Given function and environment, recommend filament with rationale:
- **PLA**: easiest, rigid, indoor prototypes
- **PETG**: better impact and moderate heat resistance
- **ABS/ASA**: higher heat, tougher environments (ventilation required)
- **TPU**: flexible/compliant parts

Recommendation output format:
- Primary material + backup option
- Why it fits
- Expected tradeoffs (warping, brittleness, stringing, etc.)

---

## 10) UX Principles
1. **Best-effort first**: always attempt generation when enough signal exists.
2. **Minimal mandatory steps**: recommendations > hard gates.
3. **Transparent confidence**: show uncertainty zones.
4. **Fast iteration**: optimize for try/tweak cycles, not first-pass perfection.
5. **Plain language**: no CAD jargon required.

---

## 11) MVP Scope
### In Scope
- Project creation and object-centric workflow
- Image upload + basic scale references
- Text + dimensions + PDF + URL ingestion
- Draft model generation (`.stl`, `.3mf`)
- Print-feedback iteration loop
- Material recommendations

### Out of Scope (Phase 1)
- Fully automated one-click perfect geometry
- Complex articulated assemblies
- Enterprise CAD collaboration features

---

## 12) Suggested Technical Architecture (High-Level)
- **Frontend**: guided wizard + project timeline
- **Backend API**: project orchestration, ingestion, exports
- **Vision service**: image parsing, segmentation, scale detection
- **Geometry service**: parametric model synthesis + mesh export
- **LLM assistant**: interview prompts and uncertainty resolution
- **Iteration service**: diff-based parameter adjustments between versions
- **Data layer**: project artifacts, model versions, metadata

---

## 13) Success Metrics
- Time to first printable prototype
- Prototype success rate by version 1/2/3
- Avg. number of tweak loops to acceptable fit
- User-reported confidence in recommendations
- Material recommendation acceptance rate

---

## 14) Immediate Next Steps
1. Define canonical part categories for MVP (clip, bracket, cap, spacer, knob).
2. Build image-input rules and fallback scales (ruler > coin > card > manual dimension).
3. Implement first geometry templates with tunable parameters.
4. Add post-print feedback form mapped to parametric deltas.
5. Ship closed alpha focused on “missing household part replacement.”
