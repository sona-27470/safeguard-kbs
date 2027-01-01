# SafeGuard KBS

**An explainable AI coursework project · Galala University**

SafeGuard is a local educational workspace demonstrating symbolic reasoning through a fictional domestic-violence scenario. A guided questionnaire converts invented answers into facts. A deterministic, goal-directed inference engine evaluates explicit IF–THEN conjunctions and shows exactly why each rule matched, was blocked, or remained unresolved.

> **Educational simulation only.** The original coursework weights, coefficients and output bands are illustrative constants, not validated clinical predictions, probabilities, advice or evidence of safety. Never enter real personal data or use the result to make real-world safety decisions.

## Highlights

- Responsive local dashboard with a step-by-step questionnaire, review/edit navigation, and four synthetic examples.
- 12 question blocks across six topic areas; explicit true, false and unknown evidence.
- 38 inspectable rules (35 indicator rules and three support-factor rules), searchable by priority, ID or condition.
- Explanation facility showing every rule goal and required condition, illustrative score composition and meta-rule decisions.
- Separate, inspectable JSON knowledge base, deterministic Python engine, stateless local JSON API and vanilla web interface.
- No paid API, ML model, GPU, database, account, or runtime package installation required.

## Quick start

Prerequisites: Python 3.10 or newer and a modern browser. From a terminal:

```bash
git clone https://github.com/sona-27470/safeguard-kbs.git
cd safeguard-kbs
python safeguard_app.py
```

The original launch command now opens the redesigned local browser workspace. If a browser does not open automatically, visit `http://127.0.0.1:8765`. To choose a different port or disable automatic opening:

```bash
python safeguard_app.py --port 8766 --no-browser
```

Stop the server with `Ctrl+C`. The server binds only to loopback and does not persist answers. The UI communicates only with the local Python process. Do not expose this demonstration publicly or use it with real scenarios.

## Demonstration workflow

1. Open **Overview**, load a synthetic example or start a blank scenario.
2. In **Scenario builder**, choose invented answers, including explicit unknowns, and review or edit any block.
3. Select **Run inference** to inspect the illustrative band, point arithmetic, unmatched positive facts, conflicts, and rule proofs.
4. Open **Knowledge base** to inspect the original rule structure, search conditions, and filter priorities.
5. Use **Clear session** to discard the in-memory scenario and prior result.

| Example | Expected coursework output | Purpose |
|---|---|---|
| Baseline | Below threshold, zero matched rules | Explicit absence vs a proof |
| Coercive control | High band, 3 matches | Conjunctions and priority floor |
| Priority lock | Critical band, 3 matches | Priority override despite support factors |
| Incomplete evidence | Partial evidence, unresolved goals | Unknown is not false |

## Architecture

```mermaid
flowchart LR
  UI[Local browser workspace] --> API[Loopback JSON API]
  KB[JSON knowledge base] --> E[Goal-directed rule engine]
  API --> S[Answer validation and fact mapping]
  S --> E
  E --> A[Weighted aggregation and meta-rules]
  E --> P[Rule proofs]
  A --> API
  P --> API
  API --> UI
```

| Path | Responsibility |
|---|---|
| `safeguard_app.py` | Local HTTP server, static UI and assessment API |
| `dv_kbs_engine.py` | Validation, fact mapping, proof evaluation and aggregation |
| `safeguard/knowledge.json` | Declarative questions, conditions, weights and coefficients |
| `safeguard/scenarios.py` | Four synthetic reproducible fixtures |
| `web/` | Responsive interface (HTML, CSS and JavaScript) |
| `tests/` | Engine, HTTP integration and optional Playwright browser tests |
| `docs/` | Reasoning and verification notes |

## Testing

```bash
python -m unittest discover -s tests -v
# Optional frontend syntax check (requires Node.js)
node --check web/app.js
# Optional real-browser test (development only)
python -m pip install playwright==1.52.0
python -m playwright install chromium
python -m tests.browser_smoke
```

The standard-library tests require no external dependencies. See [reasoning and design](docs/REASONING.md) for the model, API contract and limitations.

## Attribution and scope

The original SafeGuard coursework prototype by **Sondos Elhadad** supplied the questionnaire, rule identifiers, weighted aggregation and meta-rule concepts. This upgrade retains the academic purpose and most original rule parameters while correcting answer-state behavior, explaining unknown evidence, and removing an unsupported diagnosis-as-danger proxy. It does not claim clinical validation or production readiness. There is no declared repository-wide license; the repository owner should choose one before permitting redistribution.
