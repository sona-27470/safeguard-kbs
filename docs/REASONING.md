# Reasoning, architecture and boundaries

## Knowledge representation

`knowledge.json` is the single source of truth for 12 question blocks and 38 IF–THEN rule goals. Each goal requires all of its named conditions. The engine checks these goals in deterministic priority/ID order. It is a restricted form of backward goal checking: there are no chained derived propositions, recursion, machine learning or probabilistic calibration.

Multi-select answers assert selected facts as true and remaining choices within that block as false. Binary answers assert a Boolean. Integer ratings 0–10 map into exclusive categories (0–3 low, 4–6 medium, 7–10 high), except that physical-violence frequency and severity map zero to a separate absence category. Null or an omitted block leaves its facts unknown. Invalid keys, types and values are rejected before evaluation. Re-answering a block replaces its facts and invalidates earlier results.

A rule is **matched** when every condition is true, **blocked** when any condition is false, and **unresolved** when none is false and at least one is unknown. Each proof contains the evidence state for every condition. Positive facts outside matched rules are surfaced separately without extra points. An inconsistency between an explicit absence of physical violence and positive frequency/severity is flagged for review, not silently corrected.

## Illustrative aggregation

The historical coursework rule parameters have no validated interpretation. Each matched rule contributes its signed weight multiplied by its coefficient (the legacy JSON key is `confidence`; it is not a probability). Raw points sum positive rule contributions. Support-factor points are subtracted with a floor of zero. Meta-rule A locks the coursework band at critical after any priority-1 match. Otherwise, B floors the adjusted points at 12 when a priority-2 goal matches, and C applies a 1.20 multiplier if escalation is true and points are positive. Band boundaries are 2, 6 and 12; critical is available only through A. Results may contain unknown evidence and do not establish a real situation's safety, even with no matched rules.

## Knowledge-base changes

- Retained the original 35 indicator and three support-factor identifiers and illustrative weights/coefficients.
- Replaced the original R22 diagnosis-based condition with directly reported threats of harm alongside physical violence; removed the corresponding diagnosis input. This is an educational design choice, not an empirical finding.
- Distinguished zero from positive low physical-violence ratings; rewrote prompts in a fictional third-person frame and removed unverified prevalence/validation claims and personalized guidance or contact details.
- Maintained the original three aggregation mechanics, exposed unmatched evidence, added consistency warnings and removed stale trace accumulation.

## Local API

- `GET /api/knowledge`: questionnaire, rules, four fixed sample scenarios.
- `POST /api/assess`: JSON `{"answers":{"B02":true,"B04":0,"B06":[],"B07":null}}`. Returns score components, band, rule proofs, unknown blocks, observations and conflicts. Missing blocks are supported. Unknown IDs or invalid values return HTTP 400; non-JSON bodies receive 415; oversized requests receive 413.

The Python standard-library server binds to 127.0.0.1, validates Host and supplied Origin, limits request size, serves a fixed set of static assets, uses restrictive response headers and does not log, persist or send answers elsewhere. Browser state is memory-only and disappears on reload. This is not a hardened server, encrypted vault, or guarantee against observation by other local software or browser tools.

## Remaining limitations

Rules are hand-authored, overlap and may double-count related facts. No calibration, clinical validation, population testing or causal inference has been performed. The workspace deliberately excludes real-world assessment and advice, personalized safety instructions, data collection and external services. Unknown evidence and conflicts should be interpreted only as data-quality properties of the invented scenario. The project is intended for local academic use, not real-case or public deployment. The interface was changed from Tkinter to a local browser; the launcher filename stays the same.
