# SafeGuard KBS

A Python and Tkinter coursework prototype that demonstrates how a knowledge-based system evaluates a fictional domestic-violence scenario. The desktop questionnaire turns answers into facts, then a backward-chaining engine checks weighted IF–THEN rules and records its inference trace.

- `safeguard_app.py` provides the questionnaire and displays matched rules and the prototype score.
- `dv_kbs_engine.py` defines the facts, rules, scoring, and session state.

## Run the demo

Use Python 3 with Tkinter installed. Keep both files in the same directory and run:

```sh
python safeguard_app.py
```

Use invented answers. The score and bands are demonstration outputs from coursework rules. The public demo excludes personalized safety instructions and contact information.
