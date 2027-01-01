import unittest
from dv_kbs_engine import (BLOCKS, RULES, KBSSession, BackwardChainer, assess, validate_knowledge)
from safeguard.scenarios import SCENARIOS, baseline


class EngineTests(unittest.TestCase):
    def test_knowledge_integrity(self):
        validate_knowledge()
        self.assertEqual(len(RULES), 38)
        self.assertEqual(len(BLOCKS), 12)
        self.assertNotIn('partner_mental_health_crisis', BLOCKS['B10'].fact_names)

    def test_all_rules_have_a_matchable_goal(self):
        for key, rule in RULES.items():
            with self.subTest(rule=key):
                engine = BackwardChainer()
                for fact in rule['conditions']:
                    engine.set_fact(fact, True)
                matched, contribution = engine.evaluate_rule(key)
                self.assertTrue(matched)
                self.assertAlmostEqual(contribution, rule['weight'] * rule['confidence'])

    def test_missing_unknown_and_false_are_distinct(self):
        r = assess({'B02': True, 'B01': None})
        proof = next(p for p in r.proofs if p.id == 'R03')
        self.assertEqual(proof.status, 'unresolved')
        self.assertIsNone(proof.conditions['threatened_to_kill'])
        r = assess({'B02': True, 'B01': []})
        self.assertEqual(next(p.status for p in r.proofs if p.id == 'R03'), 'blocked')

    def test_scale_boundaries_and_zero(self):
        s = KBSSession()
        for value, fact in [(0,'violence_frequency_none'),(1,'violence_infrequent'),
                            (3,'violence_infrequent'),(4,'violence_frequent'),
                            (6,'violence_frequent'),(7,'violence_very_frequent'),(10,'violence_very_frequent')]:
            s.submit_block(BLOCKS['B04'], value)
            self.assertEqual({k for k,v in s.get_facts().items() if v}, {fact})

    def test_edit_replaces_prior_facts_and_trace(self):
        s = KBSSession()
        s.submit_block(BLOCKS['B01'], ['threatened_to_kill'])
        s.submit_block(BLOCKS['B02'], True)
        self.assertTrue(s.run_inference().critical_fired)
        self.assertEqual(len(s.trace), 38)
        s.submit_block(BLOCKS['B01'], None)
        self.assertIsNone(s.result)
        self.assertNotIn('threatened_to_kill', s.get_facts())
        self.assertFalse(s.run_inference().critical_fired)
        self.assertEqual(len(s.trace), 38)
        s.run_inference()
        self.assertEqual(len(s.trace),38)
        s.reset()
        self.assertEqual(s.answers,{})

    def test_priority_lock(self):
        r = assess({**baseline(),'B01':['threatened_to_kill'],'B02':True,
                    'B12':['has_safety_plan','has_support_network','protection_order_in_place']})
        self.assertEqual(r.verdict_tag,'critical')
        self.assertEqual(len(r.meta_rules_applied),1)
        self.assertTrue(r.meta_rules_applied[0].startswith('A'))

    def test_high_floor_with_protective_factors(self):
        r=assess({**baseline(),'B01':['strangulation_occurred'],'B12':['has_safety_plan']})
        self.assertEqual(r.verdict_tag,'high')
        self.assertAlmostEqual(r.adjusted_score,12)
        self.assertTrue(r.meta_rules_applied[0].startswith('B'))

    def test_escalation_multiplier(self):
        r=assess({**baseline(),'B03':['physical_abuse'],'B11':8,'B10':['abuse_getting_worse']})
        self.assertAlmostEqual(r.adjusted_score,r.raw_score*1.2)
        self.assertTrue(any(m.startswith('C') for m in r.meta_rules_applied))

    def test_baseline_no_score(self):
        r=assess(baseline())
        self.assertEqual(r.adjusted_score,0)
        self.assertEqual(r.proved_rules,[])
        self.assertEqual(r.unknown_blocks,[])

    def test_positive_standalone_fact_is_visible(self):
        r=assess({**baseline(),'B01':['weapon_present']})
        self.assertIn('weapon_present',r.observations)

    def test_conflict_is_flagged(self):
        r=assess({**baseline(),'B04':3})
        self.assertEqual(len(r.conflicts),1)

    def test_validation(self):
        for answers in [{'B99':True},{'B02':'false'},{'B04':True},{'B04':3.1},{'B04':11},
                        {'B01':['made_up']},{'B01':'weapon_present'},{'B01':[{}]},[]]:
            with self.subTest(answers=answers), self.assertRaises(ValueError):
                assess(answers)

    def test_golden_scenarios(self):
        for scenario, expected in zip(SCENARIOS,['monitoring','high','critical','monitoring']):
            with self.subTest(scenario=scenario['id']):
                result=assess(scenario['answers'])
                self.assertEqual(result.verdict_tag,expected)
                self.assertEqual(len(result.proofs),38)
