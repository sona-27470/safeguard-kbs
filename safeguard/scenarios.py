"""Synthetic, fixed scenarios for exercising the coursework rules."""
from dv_kbs_engine import QUESTION_BLOCKS


def baseline():
    return {q.id: [] if q.block_type == 'multi' else False if q.block_type == 'binary' else 0
            for q in QUESTION_BLOCKS}


def sample(id_, title, description, **overrides):
    return {'id': id_, 'title': title, 'description': description,
            'answers': {**baseline(), **overrides}}


SCENARIOS = [
    sample('baseline', 'Baseline', 'No positive indicators; inspect rules that do not match.'),
    sample('control', 'Coercive control', 'Explore conjunctions and overlapping facts.',
           B06=['isolates_from_support', 'controls_finances', 'prevents_employment'], B08=8),
    sample('priority', 'Priority lock', 'Explore priority override with support factors.',
           B01=['threatened_to_kill'], B02=True, B12=['has_support_network', 'has_safety_plan']),
    sample('unknown', 'Incomplete evidence', 'Observe how missing evidence affects proof status.',
           B01=None, B02=True, B03=None, B07=None),
]
