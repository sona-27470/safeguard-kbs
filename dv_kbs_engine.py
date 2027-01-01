"""Deterministic, explainable coursework inference over fictional scenarios.

The numeric parameters are illustrative, not clinical probabilities or advice.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class QuestionBlock:
    id: str
    section: str
    block_type: str
    prompt: str
    why: str
    options: list[dict[str, str]]
    scale_facts: dict[str, str] = field(default_factory=dict)
    scale_var: str = ""

    @property
    def fact_names(self) -> set[str]:
        return {o['fact'] for o in self.options} | set(self.scale_facts.values())


_DATA = json.loads((Path(__file__).parent / 'safeguard' / 'knowledge.json').read_text(encoding='utf-8'))
QUESTION_BLOCKS = [QuestionBlock(**q) for q in _DATA['questions']]
RULES = _DATA['rules']
BLOCKS = {q.id: q for q in QUESTION_BLOCKS}
KNOWN_FACTS = set().union(*(q.fact_names for q in QUESTION_BLOCKS))
PRIORITY_LABELS = {1: 'CRITICAL', 2: 'HIGH', 3: 'MODERATE', 4: 'LOW', 5: 'PROTECTIVE'}
SCORE_THRESHOLDS = [(12, 'high'), (6, 'moderate'), (2, 'low'), (0, 'monitoring')]


def validate_knowledge() -> None:
    """Fail early on duplicate or dangling knowledge entries."""
    if len(BLOCKS) != len(QUESTION_BLOCKS):
        raise ValueError('Duplicate question IDs')
    facts = [f for q in QUESTION_BLOCKS for f in q.fact_names]
    if len(facts) != len(set(facts)):
        raise ValueError('A fact belongs to multiple question blocks')
    for q in QUESTION_BLOCKS:
        if q.block_type not in {'multi', 'binary', 'scale'} or not q.fact_names:
            raise ValueError(f'Invalid question: {q.id}')
    for key, rule in RULES.items():
        cond = rule['conditions']
        if (key != rule['id'] or not cond or len(cond) != len(set(cond))
                or not set(cond) <= KNOWN_FACTS or rule['priority'] not in PRIORITY_LABELS
                or not 0 <= rule['confidence'] <= 1
                or rule['rule_type'] not in {'danger', 'protective'}
                or (rule['rule_type'] == 'protective') != (rule['priority'] == 5)
                or (rule['weight'] < 0) != (rule['rule_type'] == 'protective')):
            raise ValueError(f'Invalid rule: {key}')


validate_knowledge()


@dataclass(frozen=True)
class RuleProof:
    id: str
    status: str
    conditions: dict[str, bool | None]
    contribution: float


class BackwardChainer:
    """Check each rule goal against its required facts (no derived propositions)."""

    def __init__(self):
        self.facts: dict[str, bool] = {}
        self.trace: list[str] = []
        self.proofs: list[RuleProof] = []

    def reset(self):
        self.facts.clear()
        self.trace.clear()
        self.proofs.clear()

    def set_fact(self, key: str, value: bool):
        if key not in KNOWN_FACTS or type(value) is not bool:
            raise ValueError('Invalid fact')
        self.facts[key] = value

    def get_fact(self, key: str) -> bool | None:
        return self.facts.get(key)

    def evaluate_rule(self, rule_key: str) -> tuple[bool, float]:
        rule = RULES[rule_key]
        conditions = {f: self.get_fact(f) for f in rule['conditions']}
        values = conditions.values()
        status = 'blocked' if False in values else 'unresolved' if None in values else 'matched'
        contribution = rule['weight'] * rule['confidence'] if status == 'matched' else 0.0
        self.proofs.append(RuleProof(rule_key, status, conditions, contribution))
        self.trace.append(f'{rule_key}: {status}; ' + ', '.join(
            f"{f}={'unknown' if v is None else str(v).lower()}" for f, v in conditions.items()))
        return status == 'matched', contribution

    def run(self) -> list[tuple[str, float]]:
        self.trace.clear()
        self.proofs.clear()
        proved = []
        for key in sorted(RULES, key=lambda k: (RULES[k]['priority'], k)):
            matched, contribution = self.evaluate_rule(key)
            if matched:
                proved.append((key, contribution))
        return proved


@dataclass
class AssessmentResult:
    raw_score: float
    adjusted_score: float
    verdict_label: str
    verdict_tag: str
    verdict_detail: str
    proved_rules: list[tuple[str, float]]
    meta_rules_applied: list[str]
    critical_fired: bool
    conflicts: list[str] = field(default_factory=list)
    triggered_rules: list[tuple[str, float]] = field(default_factory=list)
    protective_total: float = 0.0
    proofs: list[RuleProof] = field(default_factory=list)
    unknown_blocks: list[str] = field(default_factory=list)
    observations: list[str] = field(default_factory=list)


def aggregate(proved: list[tuple[str, float]], facts: dict[str, bool]) -> AssessmentResult:
    danger = [(k, c) for k, c in proved if RULES[k]['rule_type'] == 'danger']
    protective = sum(abs(c) for k, c in proved if RULES[k]['rule_type'] == 'protective')
    raw = sum(c for _, c in danger)
    adjusted = max(0.0, raw - protective)
    meta = []
    critical = any(RULES[k]['priority'] == 1 for k, _ in danger)
    if critical:
        meta.append('A · Priority-1 match locks the illustrative band; support points cannot change the band.')
    elif any(RULES[k]['priority'] == 2 for k, _ in danger) and adjusted < 12:
        adjusted = 12.0
        meta.append('B · Priority-2 match applies the configured 12-point floor.')
    if not critical and facts.get('abuse_getting_worse') and adjusted > 0:
        adjusted *= 1.2
        meta.append('C · Escalation fact applies the configured ×1.20 multiplier.')
    tag = 'critical' if critical else next(t for threshold, t in SCORE_THRESHOLDS if adjusted >= threshold)
    label = 'Below threshold' if tag == 'monitoring' else tag.title() + ' (coursework band)'
    return AssessmentResult(raw, adjusted, label, tag,
        'Illustrative rule arithmetic only; not a real-world risk estimate or safety determination.',
        proved, meta, critical, triggered_rules=proved, protective_total=protective)


def normalize_answer(block: QuestionBlock, answer: Any) -> Any:
    """None explicitly means unknown; reject invalid types and non-integer scales."""
    if answer is None:
        return None
    if block.block_type == 'multi':
        if not isinstance(answer, (set, list, tuple)) or any(type(v) is not str for v in answer):
            raise ValueError(f'{block.id}: expected a list of facts')
        selected = set(answer)
        if not selected <= block.fact_names:
            raise ValueError(f'{block.id}: unknown option')
        return sorted(selected)
    if block.block_type == 'binary':
        if type(answer) is not bool:
            raise ValueError(f'{block.id}: expected a Boolean')
        return answer
    if type(answer) is not int or not 0 <= answer <= 10:
        raise ValueError(f'{block.id}: expected an integer from 0 to 10')
    return answer


class KBSSession:
    """In-memory answer state. Editing a block invalidates prior inference."""

    def __init__(self):
        self._engine = BackwardChainer()
        self.result: AssessmentResult | None = None
        self.answers: dict[str, Any] = {}

    def reset(self):
        self._engine.reset()
        self.result = None
        self.answers.clear()

    @property
    def trace(self):
        return list(self._engine.trace)

    def submit_block(self, block: QuestionBlock, answer_data: Any):
        if block.id not in BLOCKS or BLOCKS[block.id] != block:
            raise ValueError('Unknown question block')
        answer = normalize_answer(block, answer_data)
        for fact in block.fact_names:
            self._engine.facts.pop(fact, None)
        self.answers[block.id] = answer
        self.result = None
        self._engine.trace.clear()
        self._engine.proofs.clear()
        if answer is None:
            return
        if block.block_type == 'multi':
            for fact in block.fact_names:
                self._engine.set_fact(fact, fact in answer)
        elif block.block_type == 'binary':
            self._engine.set_fact(block.options[0]['fact'], answer)
        else:
            level = 'none' if answer == 0 and 'none' in block.scale_facts else (
                'low' if answer <= 3 else 'medium' if answer <= 6 else 'high')
            for label, fact in block.scale_facts.items():
                self._engine.set_fact(fact, label == level)

    def run_inference(self):
        facts = self.get_facts()
        self.result = aggregate(self._engine.run(), facts)
        self.result.proofs = list(self._engine.proofs)
        self.result.unknown_blocks = [q.id for q in QUESTION_BLOCKS if self.answers.get(q.id) is None]
        covered = {f for key, _ in self.result.proved_rules for f in RULES[key]['conditions']}
        # Positive unmatched facts are visible rather than silently ignored. No extra points.
        self.result.observations = sorted(f for f, v in facts.items() if v and f not in covered)
        if facts.get('physical_abuse') is False and any(facts.get(f) for f in (
            'violence_frequent', 'violence_very_frequent', 'violence_infrequent',
            'violence_mild', 'violence_moderate', 'violence_severe')):
            self.result.conflicts.append('Physical violence was marked absent, but a positive frequency or severity rating was entered. Review B03–B05.')
        return self.result

    def get_facts(self):
        return dict(self._engine.facts)


def assess(answers: dict[str, Any]) -> AssessmentResult:
    if not isinstance(answers, dict) or not set(answers) <= BLOCKS.keys():
        raise ValueError('Expected answers keyed by known question ID')
    session = KBSSession()
    for key, answer in answers.items():
        session.submit_block(BLOCKS[key], answer)
    return session.run_inference()
