
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional



@dataclass
class QuestionBlock:
    id:          str
    section:     str
    block_type:  str        # "multi" | "binary" | "scale"
    prompt:      str
    why:         str        # explanation facility: WHY this is asked
    options:     List[dict] # each: {"fact": str, "label": str}
    scale_facts: dict = field(default_factory=dict)  # level → fact name
    scale_var:   str  = ""                           # label for CLI trace


QUESTION_BLOCKS: List[QuestionBlock] = [

    # ── SECTION 1: IMMEDIATE SAFETY ──────────────────────────────────────────

    QuestionBlock(
        id="B01", section="Immediate Safety",
        block_type="multi",
        prompt="Select ALL that currently apply to your situation:",
        why=(
            "These are the highest-priority lethality indicators from the validated "
            "Danger Assessment Scale (Campbell, 2004). They are asked first because "
            "any single one can indicate an immediate threat to life, and the presence "
            "of any of these changes every recommendation the system produces."
        ),
        options=[
            {"fact": "weapon_present",           "label": "There is a weapon (gun, knife, etc.) in the home"},
            {"fact": "strangulation_occurred",   "label": "My partner has choked or strangled me"},
            {"fact": "threatened_to_kill",       "label": "My partner has threatened to kill me"},
            {"fact": "abuser_threatens_suicide", "label": "My partner threatens to kill themselves if I leave"},
            {"fact": "protection_order_violated","label": "My partner has violated a restraining or protection order"},
        ],
    ),

    QuestionBlock(
        id="B02", section="Immediate Safety",
        block_type="binary",
        prompt="Have you recently separated from your partner, or are you planning to leave soon?",
        why=(
            "Research shows that 75% of domestic homicides occur at or shortly after "
            "the point of separation (Humphreys & Thiara, 2002). This single factor "
            "dramatically changes the risk level and the type of safety planning needed."
        ),
        options=[{"fact": "recently_separated", "label": "Yes"}],
    ),

    # ── SECTION 2: PHYSICAL & SEXUAL VIOLENCE ────────────────────────────────

    QuestionBlock(
        id="B03", section="Physical and Sexual Violence",
        block_type="multi",
        prompt="Which of the following have occurred in your relationship?",
        why=(
            "Confirmed physical and sexual abuse are primary risk indicators per WHO "
            "clinical guidelines. Violence during pregnancy, harm to pets, and threats "
            "to children are escalation indicators that raise the danger level and "
            "activate higher-priority rules."
        ),
        options=[
            {"fact": "physical_abuse",        "label": "Physical violence (hitting, kicking, pushing, burning, etc.)"},
            {"fact": "sexual_abuse",          "label": "Forced or coerced sexual acts"},
            {"fact": "violence_in_pregnancy", "label": "Violence occurred while I was pregnant"},
            {"fact": "harm_to_pets",          "label": "Partner has harmed or threatened my pets"},
            {"fact": "threatens_children",    "label": "Partner has threatened to harm or take my children"},
        ],
    ),

    QuestionBlock(
        id="B04", section="Physical and Sexual Violence",
        block_type="scale",
        prompt="How often does physical conflict or violence occur? (0 = never, 10 = daily)",
        why=(
            "Violence frequency determines whether this is an isolated event or an "
            "entrenched pattern. Very frequent violence (7-10) activates rule R07. "
            "Moderate frequency (4-6) contributes to rule R20. "
            "Infrequent violence (0-3) is still recorded and may combine with other factors."
        ),
        options=[],
        scale_facts={
            "low":    "violence_infrequent",
            "medium": "violence_frequent",
            "high":   "violence_very_frequent",
        },
        scale_var="violence_frequency",
    ),

    QuestionBlock(
        id="B05", section="Physical and Sexual Violence",
        block_type="scale",
        prompt="How severe is the physical violence when it occurs? (0 = none, 10 = life-threatening)",
        why=(
            "Severity escalation is one of the strongest predictors of future lethal "
            "violence. Severe violence (7-10) activates rule R06 when combined with "
            "escalation, and rule R20 with frequent mild-moderate violence. "
            "All severity levels are recorded to build a complete risk picture."
        ),
        options=[],
        scale_facts={
            "low":    "violence_mild",
            "medium": "violence_moderate",
            "high":   "violence_severe",
        },
        scale_var="violence_severity",
    ),

    # ── SECTION 3: COERCIVE CONTROL ──────────────────────────────────────────

    QuestionBlock(
        id="B06", section="Coercive Control",
        block_type="multi",
        prompt="Which of the following does your partner do?",
        why=(
            "These behaviours form the 'coercive control' pattern (Stark, 2007). "
            "Isolation, financial control, surveillance, employment prevention, and "
            "stalking are tools abusers use to trap victims. The system checks "
            "for combinations that activate specific coercive control rules."
        ),
        options=[
            {"fact": "isolates_from_support",  "label": "Prevents me from seeing family or friends"},
            {"fact": "controls_finances",       "label": "Controls all or most household finances"},
            {"fact": "prevents_employment",     "label": "Prevents me from working or having my own income"},
            {"fact": "monitors_communications", "label": "Monitors my phone, email, or location without consent"},
            {"fact": "follows_or_stalks",       "label": "Follows me or physically tracks my whereabouts"},
            {"fact": "immigration_threat",      "label": "Threatens to use my immigration or residency status against me"},
        ],
    ),

    QuestionBlock(
        id="B07", section="Coercive Control",
        block_type="scale",
        prompt="How would you rate your partner's jealousy or possessiveness? (0 = none, 10 = extreme)",
        why=(
            "Pathological jealousy is present in the majority of domestic homicide "
            "cases. Extreme jealousy (7-10) activates the 'jealousy_extreme' fact "
            "used in rule R15. Moderate jealousy (4-6) activates 'jealousy_moderate' "
            "used in rule R25. Low jealousy (0-3) activates 'jealousy_low' used "
            "in rule R31 as a baseline indicator."
        ),
        options=[],
        scale_facts={
            "low":    "jealousy_low",
            "medium": "jealousy_moderate",
            "high":   "jealousy_extreme",
        },
        scale_var="jealousy_level",
    ),

    QuestionBlock(
        id="B08", section="Coercive Control",
        block_type="scale",
        prompt="How much does your partner control your daily decisions and freedom? (0 = not at all, 10 = completely)",
        why=(
            "High control (7-10) activates 'control_high', used in rules R10 and R13 "
            "to detect intimate terrorism patterns (Johnson, 2008). Moderate control "
            "(4-6) activates 'control_moderate' used in rules R19 and R24. Low control "
            "(0-3) activates 'control_low' used in rule R31."
        ),
        options=[],
        scale_facts={
            "low":    "control_low",
            "medium": "control_moderate",
            "high":   "control_high",
        },
        scale_var="control_level",
    ),

    # ── SECTION 4: EMOTIONAL & VERBAL ABUSE ──────────────────────────────────

    QuestionBlock(
        id="B09", section="Emotional and Verbal Abuse",
        block_type="multi",
        prompt="Which of the following have you experienced?",
        why=(
            "Verbal degradation and emotional abuse are recognised forms of abuse and "
            "reliable escalation indicators. Threats to harm (short of death threats) "
            "predict future physical violence. Self-harm ideation combined with severe "
            "emotional abuse triggers the mental health safety rule (R19)."
            
        ),
        options=[
            {"fact": "verbal_degradation",      "label": "Regular humiliation, insults, or degradation"},
            {"fact": "threats_to_harm",          "label": "Threats to hurt me (not necessarily kill me)"},
            {"fact": "severe_emotional_abuse",   "label": "Severe, ongoing emotional abuse"},
            {"fact": "victim_self_harm_ideation","label": "I have had thoughts of harming myself because of the abuse"},
        ],
    ),

    # ── SECTION 5: CONTEXT & HISTORY ─────────────────────────────────────────

    QuestionBlock(
        id="B10", section="Context and History",
        block_type="multi",
        prompt="Which of the following apply to your situation?",
        why=(
            "These contextual factors each independently raise risk. Substance abuse "
            "reduces abuser self-control. Untreated mental health crises increase "
            "unpredictability. Prior police contact shows an established pattern. "
            "Children witnessing abuse and escalation over time are strong lethality "
            "predictors. Each activates one or more rules in the knowledge base."
        ),
        options=[
            {"fact": "partner_substance_abuse",      "label": "My partner misuses alcohol or drugs"},
            {"fact": "partner_mental_health_crisis", "label": "My partner has untreated serious mental illness"},
            {"fact": "prior_police_contact",         "label": "Police have been involved in our relationship before"},
            {"fact": "children_witness_abuse",       "label": "Children in the household witness the abuse"},
            {"fact": "abuse_getting_worse",          "label": "The abuse has been getting worse over time"},
        ],
    ),

    QuestionBlock(
        id="B11", section="Context and History",
        block_type="scale",
        prompt="How afraid are you of your partner right now? (0 = not at all, 10 = terrified)",
        why=(
            "Subjective fear is one of the most validated lethality indicators "
            "(Campbell, 2004). High fear (7-10) activates 'fear_high' used in "
            "rule R12. Moderate fear (4-6) activates 'fear_moderate' used in rules "
            "R18 and R26. Low fear (0-3) activates 'fear_low' used in rule R32."
        ),
        options=[],
        scale_facts={
            "low":    "fear_low",
            "medium": "fear_moderate",
            "high":   "fear_high",
        },
        scale_var="fear_level",
    ),

    # ── SECTION 6: PROTECTIVE FACTORS ────────────────────────────────────────

    QuestionBlock(
        id="B12", section="Protective Factors",
        block_type="multi",
        prompt="Which of the following are currently in place for you?",
        why=(
            "Protective factors reduce the overall risk score through rules P01, P02, "
            "and P03. They do not override CRITICAL verdicts (Meta-Rule A prevents "
            "this), but they meaningfully lower moderate and high risk scores and "
            "shape the personalised safety plan the system generates."
        ),
        options=[
            {"fact": "has_safety_plan",          "label": "I have a safety plan in place"},
            {"fact": "has_support_network",       "label": "I have trusted friends or family I can turn to"},
            {"fact": "protection_order_in_place", "label": "I have a legal protection or restraining order"},
        ],
    ),
]



RULES: Dict[str, dict] = {


    #  PRIORITY 1 — CRITICAL DANGER
    #  Any proved CRITICAL rule → verdict locked at CRITICAL (Meta-Rule A)


    "R01": {
        "id": "R01", "priority": 1, "weight": 10.0, "rule_type": "danger",

        "conditions": ["weapon_present", "strangulation_occurred"],
        "label": "CRITICAL — Weapon present combined with strangulation history",
        "confidence": 0.97,
    },

    "R02": {
        "id": "R02", "priority": 1, "weight": 9.5, "rule_type": "danger",
        "conditions": ["threatened_to_kill", "weapon_present"],
        "label": "CRITICAL — Death threat combined with weapon access",
        "confidence": 0.95,
    },

    "R03": {
        "id": "R03", "priority": 1, "weight": 9.8, "rule_type": "danger",
        "conditions": ["recently_separated", "threatened_to_kill"],
        "label": "CRITICAL — Death threat at the point of separation",
        "confidence": 0.96,
    },

    "R04": {
        "id": "R04", "priority": 1, "weight": 9.3, "rule_type": "danger",
        "conditions": ["strangulation_occurred", "recently_separated"],
        "label": "CRITICAL — Strangulation history at point of separation",
        "confidence": 0.94,
    },

    "R05": {
        "id": "R05", "priority": 1, "weight": 9.0, "rule_type": "danger",
        "conditions": ["protection_order_violated", "weapon_present"],
        "label": "CRITICAL — Protection order violated with weapon in the home",
        "confidence": 0.93,
    },


    #  PRIORITY 2 — HIGH DANGER


    "R06": {
        "id": "R06", "priority": 2, "weight": 7.0, "rule_type": "danger",
        "conditions": ["violence_severe", "abuse_getting_worse"],
        "label": "HIGH — Severe violence that is actively escalating",
        "confidence": 0.90,
    },

    "R07": {
        "id": "R07", "priority": 2, "weight": 6.5, "rule_type": "danger",
        "conditions": ["violence_very_frequent", "physical_abuse"],
        "label": "HIGH — Confirmed physical violence occurring very frequently",
        "confidence": 0.88,
    },

    "R08": {
        "id": "R08", "priority": 2, "weight": 7.5, "rule_type": "danger",
        "conditions": ["strangulation_occurred"],
        "label": "HIGH — Strangulation has occurred (standalone serious indicator)",
        "confidence": 0.92,
    },

    "R09": {
        "id": "R09", "priority": 2, "weight": 6.0, "rule_type": "danger",
        "conditions": ["violence_in_pregnancy"],
        "label": "HIGH — Violence has occurred during pregnancy",
        "confidence": 0.89,
    },

    "R10": {
        "id": "R10", "priority": 2, "weight": 6.5, "rule_type": "danger",
        "conditions": ["sexual_abuse", "control_high"],
        "label": "HIGH — Sexual abuse combined with extreme controlling behaviour",
        "confidence": 0.87,
    },

    "R11": {
        "id": "R11", "priority": 2, "weight": 5.5, "rule_type": "danger",
        "conditions": ["abuser_threatens_suicide", "recently_separated"],
        "label": "HIGH — Abuser threatens suicide at point of separation",
        "confidence": 0.84,
    },


    #  PRIORITY 3 — MODERATE DANGER


    "R12": {
        "id": "R12", "priority": 3, "weight": 4.5, "rule_type": "danger",
        "conditions": ["physical_abuse", "fear_high"],
        "label": "MODERATE-HIGH — Physical abuse with high subjective fear",
        "confidence": 0.85,
    },

    "R13": {
        "id": "R13", "priority": 3, "weight": 4.0, "rule_type": "danger",
        "conditions": ["isolates_from_support", "controls_finances", "control_high"],
        "label": "MODERATE — Full coercive control triad active",
        "confidence": 0.83,
    },

    "R14": {
        "id": "R14", "priority": 3, "weight": 4.0, "rule_type": "danger",
        "conditions": ["partner_substance_abuse", "physical_abuse"],
        "label": "MODERATE — Substance abuse combined with confirmed physical violence",
        "confidence": 0.82,
    },

    "R15": {
        "id": "R15", "priority": 3, "weight": 3.5, "rule_type": "danger",
        "conditions": ["jealousy_extreme", "monitors_communications"],
        "label": "MODERATE — Extreme jealousy combined with active surveillance",
        "confidence": 0.80,
    },

    "R16": {
        "id": "R16", "priority": 3, "weight": 4.0, "rule_type": "danger",
        "conditions": ["threats_to_harm", "prior_police_contact"],
        "label": "MODERATE — Ongoing threats with an established police record",
        "confidence": 0.81,
    },

    "R17": {
        "id": "R17", "priority": 3, "weight": 4.5, "rule_type": "danger",
        "conditions": ["threatens_children"],
        "label": "MODERATE-HIGH — Children are being directly threatened",
        "confidence": 0.88,
    },

    "R18": {
        "id": "R18", "priority": 3, "weight": 4.0, "rule_type": "danger",
        "conditions": ["abuse_getting_worse", "fear_moderate"],
        "label": "MODERATE — Escalating abuse with reported moderate fear",
        "confidence": 0.79,
    },

    "R19": {
        "id": "R19", "priority": 3, "weight": 4.5, "rule_type": "danger",
        "conditions": ["severe_emotional_abuse", "victim_self_harm_ideation"],
        "label": "MODERATE — Severe emotional abuse causing self-harm ideation",
        "confidence": 0.86,
    },

    "R20": {
        "id": "R20", "priority": 3, "weight": 3.5, "rule_type": "danger",
        "conditions": ["violence_frequent", "violence_moderate"],
        "label": "MODERATE — Moderate violence occurring frequently",
        "confidence": 0.78,
    },

    "R21": {
        "id": "R21", "priority": 3, "weight": 3.5, "rule_type": "danger",
        "conditions": ["follows_or_stalks", "physical_abuse"],
        "label": "MODERATE — Stalking behaviour combined with physical violence",
        "confidence": 0.82,
    },

    "R22": {
        "id": "R22", "priority": 3, "weight": 3.0, "rule_type": "danger",
        "conditions": ["partner_mental_health_crisis", "physical_abuse"],
        "label": "MODERATE — Untreated mental health crisis with physical violence",
        "confidence": 0.77,
    },

    "R23": {
        "id": "R23", "priority": 3, "weight": 3.0, "rule_type": "danger",
        "conditions": ["harm_to_pets", "physical_abuse"],
        "label": "MODERATE — Harm to pets combined with physical violence",
        "confidence": 0.76,
    },


    #  PRIORITY 4 — LOW DANGER / EARLY WARNING SIGNS


    "R24": {
        "id": "R24", "priority": 4, "weight": 2.5, "rule_type": "danger",
        "conditions": ["verbal_degradation", "control_moderate"],
        "label": "LOW — Verbal degradation with moderate controlling behaviour",
        "confidence": 0.72,
    },

    "R25": {
        "id": "R25", "priority": 4, "weight": 2.0, "rule_type": "danger",
        "conditions": ["jealousy_moderate", "monitors_communications"],
        "label": "LOW — Moderate jealousy with active surveillance behaviour",
        "confidence": 0.70,
    },

    "R26": {
        "id": "R26", "priority": 4, "weight": 2.5, "rule_type": "danger",
        "conditions": ["partner_substance_abuse", "fear_moderate"],
        "label": "LOW-MODERATE — Partner substance abuse with reported fear",
        "confidence": 0.73,
    },

    "R27": {
        "id": "R27", "priority": 4, "weight": 2.5, "rule_type": "danger",
        "conditions": ["immigration_threat"],
        "label": "LOW-MODERATE — Immigration status used as a control mechanism",
        "confidence": 0.74,
    },

    "R28": {
        "id": "R28", "priority": 4, "weight": 2.0, "rule_type": "danger",
        "conditions": ["prevents_employment", "isolates_from_support"],
        "label": "LOW-MODERATE — Employment prevention combined with social isolation",
        "confidence": 0.71,
    },

    "R29": {
        "id": "R29", "priority": 4, "weight": 2.0, "rule_type": "danger",
        "conditions": ["children_witness_abuse"],
        "label": "LOW-MODERATE — Children are witnessing abuse in the household",
        "confidence": 0.76,
    },

    "R30": {
        "id": "R30", "priority": 4, "weight": 1.5, "rule_type": "danger",
        "conditions": ["violence_infrequent", "violence_mild", "verbal_degradation"],
        "label": "LOW — Infrequent mild physical violence with verbal abuse",
        "confidence": 0.65,
    },

    "R31": {
        "id": "R31", "priority": 4, "weight": 1.5, "rule_type": "danger",
        "conditions": ["jealousy_low", "control_low", "threats_to_harm"],
        "label": "LOW — Threats to harm despite low control and jealousy levels",
        "confidence": 0.64,
    },

    "R32": {
        "id": "R32", "priority": 4, "weight": 1.0, "rule_type": "danger",
        "conditions": ["fear_low", "partner_substance_abuse", "verbal_degradation"],
        "label": "LOW — Early warning pattern: substance abuse with verbal abuse",
        "confidence": 0.60,
    },



    #  PRIORITY 1 — CRITICAL 


    "R33": {
        "id": "R33", "priority": 1, "weight": 9.2, "rule_type": "danger",
        "conditions": ["weapon_present", "recently_separated"],
        "label": "CRITICAL — Weapon in the home at the point of separation",
        "confidence": 0.93,
    },


    #  PRIORITY 2 — HIGH 


    "R34": {
        "id": "R34", "priority": 2, "weight": 5.5, "rule_type": "danger",
        "conditions": ["isolates_from_support", "controls_finances", "prevents_employment"],
        "label": "HIGH — Complete economic and social entrapment",
        "confidence": 0.82,
    },


    #  PRIORITY 3 — MODERATE (new)


    "R35": {
        "id": "R35", "priority": 3, "weight": 3.8, "rule_type": "danger",
        "conditions": ["fear_high", "abuse_getting_worse"],
        "label": "MODERATE — High subjective fear with confirmed escalation",
        "confidence": 0.76,
    },


    #  PRIORITY 5 — PROTECTIVE FACTORS (subtract from risk score)


    "P01": {
        "id": "P01", "priority": 5, "weight": -2.5, "rule_type": "protective",
        "conditions": ["has_safety_plan"],
        "label": "PROTECTIVE — A safety plan is already in place",
        "confidence": 0.80,
    },

    "P02": {
        "id": "P02", "priority": 5, "weight": -2.0, "rule_type": "protective",
        "conditions": ["has_support_network"],
        "label": "PROTECTIVE — A support network is available",
        "confidence": 0.75,
    },

    "P03": {
        "id": "P03", "priority": 5, "weight": -1.5, "rule_type": "protective",
        "conditions": ["protection_order_in_place"],
        "label": "PROTECTIVE — A legal protection order is in place",
        "confidence": 0.70,
    },
}


# Readable priority labels for output
PRIORITY_LABELS = {1: "CRITICAL", 2: "HIGH", 3: "MODERATE", 4: "LOW", 5: "PROTECTIVE"}




class BackwardChainer:


    def __init__(self):
        self.facts: Dict[str, bool] = {}
        self.trace: List[str] = []

    def reset(self):
        self.facts = {}
        self.trace = []

    def set_fact(self, key: str, value: bool):
        self.facts[key] = bool(value)

    def get_fact(self, key: str) -> bool:
        return self.facts.get(key, False)

    def evaluate_rule(self, rule_key: str) -> Tuple[bool, float]:
        
        rule          = RULES[rule_key]
        conditions    = rule["conditions"]
        priority_name = PRIORITY_LABELS[rule["priority"]]

        self.trace.append(
            f"\n{'='*62}\n"
            f"[GOAL — {rule['id']} | Priority {rule['priority']}: {priority_name}]\n"
            f"  {rule['label']}\n"
            f"  Conditions to verify: {conditions}\n"
            f"{'='*62}"
        )

        all_true = True
        for cond in conditions:
            val    = self.get_fact(cond)
            status = "✔ TRUE " if val else "✗ FALSE"
            self.trace.append(f"  [{status}]  {cond}")
            if not val:
                all_true = False

        if all_true:
            contrib = rule["weight"] * rule["confidence"]
            self.trace.append(
                f"  ─────────────────────────────────────────────\n"
                f"  → RULE PROVED ✔\n"
                f"  → Contribution: {rule['weight']:.1f} × {rule['confidence']:.2f} "
                f"= {contrib:.2f}"
            )
            return True, contrib
        else:
            self.trace.append(
                "  ─────────────────────────────────────────────\n"
                "  → Rule not proved (one or more conditions are False)"
            )
            return False, 0.0

    def run(self) -> List[Tuple[str, float]]:
        """
        Run backward chaining over all 35 rules, ordered by priority (high first).

        Returns list of (rule_key, score_contribution) for all proved rules.
        """
        proved  = []
        ordered = sorted(RULES.keys(), key=lambda k: RULES[k]["priority"])

        active = [k for k, v in self.facts.items() if v]
        self.trace.append(
            "\n" + "="*62 + "\n"
            "  BACKWARD CHAINING INFERENCE ENGINE — START\n"
            f"  Rules to evaluate  : {len(ordered)} "
            f"(35 danger rules + 3 protective rules)\n"
            f"  Facts active (True): {active}\n"
            + "="*62
        )

        for rk in ordered:
            proved_flag, contrib = self.evaluate_rule(rk)
            if proved_flag:
                proved.append((rk, contrib))

        self.trace.append(
            f"\n{'='*62}\n"
            f"  INFERENCE COMPLETE\n"
            f"  Rules proved : {len(proved)} / {len(ordered)}\n"
            + "="*62
        )
        return proved


# =============================================================================
#  AGGREGATION ENGINE
# =============================================================================

SCORE_THRESHOLDS = [
    # NOTE: CRITICAL is intentionally absent here.
    # A CRITICAL verdict is ONLY produced by Meta-Rule A (critical_fired=True),
    # when at least one Priority-1 rule is proved.
    # No raw score, however high, can produce a CRITICAL verdict on its own.
    # This prevents HIGH-tier rules from arithmetically summing into a CRITICAL label.
    (12.0, "HIGH DANGER",      "high",       "Rule-engine demonstration output."),
    (6.0,  "MODERATE DANGER",  "moderate",   "Rule-engine demonstration output."),
    (2.0,  "LOW DANGER",       "low",        "Rule-engine demonstration output."),
    (0.0,  "LOW / MONITORING", "monitoring", "Rule-engine demonstration output."),
]


@dataclass
class AssessmentResult:
    raw_score:          float
    adjusted_score:     float
    verdict_label:      str
    verdict_tag:        str
    verdict_detail:     str
    proved_rules:       List[Tuple[str, float]]
    meta_rules_applied: List[str]
    critical_fired:     bool
    conflicts:          List[str] = field(default_factory=list)

    triggered_rules:    List[Tuple[str, float]] = field(default_factory=list)


def aggregate(proved: List[Tuple[str, float]], facts: Dict[str, bool]) -> AssessmentResult:
    """Combine proved rule contributions into a final verdict + meta-rules.

    Meta-Rules applied (in order):
      A — CRITICAL lock  : any Priority-1 rule proved → verdict = CRITICAL,
                           no protective factor can override.
      B — HIGH floor     : any Priority-2 rule proved → adjusted score floored
                           at 12.0, so protective factors cannot drop verdict
                           below HIGH.
      C — ESCALATION AMP : abuse_getting_worse fact is True → multiply the
                           adjusted score by 1.20 (20% amplification).
                           Applied after A and B; does not affect CRITICAL.
                           Rationale: escalating abuse is a stronger near-term
                           predictor than the static snapshot of current facts.
    """
    danger_proved     = [(k, c) for k, c in proved if RULES[k]["rule_type"] == "danger"]
    protective_proved = [(k, c) for k, c in proved if RULES[k]["rule_type"] == "protective"]

    raw_score      = sum(c for _, c in danger_proved)
    protective_sum = sum(abs(c) for _, c in protective_proved)
    adjusted_score = max(0.0, raw_score - protective_sum)

    meta_rules: List[str] = []
    conflicts:  List[str] = []

    # META-RULE A: CRITICAL lock
    # If any priority-1 rule is proved, verdict = CRITICAL regardless of
    # protective factors. Rationale: no safety plan eliminates an active
    # lethal threat.
    critical_fired = any(RULES[k]["priority"] == 1 for k, _ in danger_proved)
    if critical_fired:
        meta_rules.append(
            "META-RULE A: A CRITICAL priority rule has been proved.\n"
            "        Verdict is locked at CRITICAL DANGER regardless of any protective factors.\n"
            "        Rationale: Protective factors reduce risk but cannot eliminate an active "
            "lethal threat."
        )

    # META-RULE B: HIGH floor
    # If HIGH danger rules are proved but protective factors reduce the score
    # below the HIGH threshold, enforce a minimum score of 12.0.
    high_fired = any(RULES[k]["priority"] == 2 for k, _ in danger_proved)
    if not critical_fired and high_fired and adjusted_score < 12.0:
        meta_rules.append(
            f"META-RULE B: HIGH danger rules proved, but protective factors reduced the score\n"
            f"        to {adjusted_score:.1f}. Score raised to minimum 12.0 (HIGH DANGER).\n"
            f"        Rationale: Protective factors reduce risk but cannot make a high-danger "
            f"situation safe."
        )
        adjusted_score = 12.0

    # META-RULE C: ESCALATION AMPLIFIER
    # If the user confirmed that abuse is getting worse, amplify the adjusted
    # score by 20%. Applied only when NOT already CRITICAL (which is already
    # the maximum verdict). The amplifier reflects that trajectory — not just
    # current state — is the strongest near-term predictor of escalation to
    # lethal violence (Campbell et al., 2009; Stark, 2007).
    #
    # Read the fact directly from the fact base — Meta-rules must depend
    # on facts, not on which rules happened to fire. A rule containing
    # abuse_getting_worse might not fire for other reasons, yet the fact
    # itself is still True and should trigger the amplifier.
    escalation_active = bool(facts.get("abuse_getting_worse", False))
    if not critical_fired and escalation_active and adjusted_score > 0:
        pre_amp = adjusted_score
        adjusted_score = round(adjusted_score * 1.20, 2)
        meta_rules.append(
            f"META-RULE C: Abuse is confirmed as escalating (abuse_getting_worse = True).\n"
            f"        Score amplified by 20%: {pre_amp:.2f} → {adjusted_score:.2f}.\n"
            f"        Rationale: Escalating trajectory is a stronger near-term lethality\n"
            f"        predictor than a static snapshot of current risk factors alone."
        )

    # Determine verdict
    # CRITICAL is set directly from critical_fired — never from score.
    # SCORE_THRESHOLDS intentionally contains no CRITICAL band.
    if critical_fired:
        verdict_label  = "CRITICAL DANGER"
        verdict_tag    = "critical"
        verdict_detail = "Rule-engine demonstration output."
    else:
        verdict_label  = "LOW / MONITORING"
        verdict_tag    = "monitoring"
        verdict_detail = "Rule-engine demonstration output."
        for threshold, label, tag, detail in SCORE_THRESHOLDS:
            if adjusted_score >= threshold:
                verdict_label, verdict_tag, verdict_detail = label, tag, detail
                break

    result = AssessmentResult(
        raw_score=raw_score,
        adjusted_score=adjusted_score,
        verdict_label=verdict_label,
        verdict_tag=verdict_tag,
        verdict_detail=verdict_detail,
        proved_rules=proved,
        meta_rules_applied=meta_rules,
        critical_fired=critical_fired,
        conflicts=conflicts,
        triggered_rules=proved, 
    )
    return result


# =============================================================================
#  KBS SESSION
# =============================================================================

class KBSSession:
    """Stateful session object — one instance per user assessment."""

    def __init__(self):
        self._engine = BackwardChainer()
        self.result:  Optional[AssessmentResult] = None
        self.answers: Dict[str, object] = {}

    def reset(self):
        self._engine.reset()
        self.result  = None
        self.answers = {}

    @property
    def trace(self) -> List[str]:
        return self._engine.trace

    def submit_block(self, block: QuestionBlock, answer_data):
        """
        Process one question block and assert facts into the fact base.

        answer_data types by block_type:
          "multi"  → set of selected fact strings
          "binary" → bool (True = yes, False = no)
          "scale"  → float 0–10, mapped to exclusive low/medium/high facts:
                     0–3  → low-level fact = True
                     4–6  → medium-level fact = True
                     7–10 → high-level fact = True
        """
        self.answers[block.id] = answer_data

        if block.block_type == "multi":
            selected: set = answer_data
            for opt in block.options:
                self._engine.set_fact(opt["fact"], opt["fact"] in selected)

        elif block.block_type == "binary":
            self._engine.set_fact(block.options[0]["fact"], bool(answer_data))

        elif block.block_type == "scale":
            val = float(answer_data)
            if val <= 3.0:
                level = "low"
            elif val <= 6.0:
                level = "medium"
            else:
                level = "high"
            for lvl, fact_key in block.scale_facts.items():
                self._engine.set_fact(fact_key, lvl == level)

    def run_inference(self) -> AssessmentResult:
        proved      = self._engine.run()
        self.result = aggregate(proved, dict(self._engine.facts))
        return self.result

    def get_facts(self) -> Dict[str, bool]:
        return dict(self._engine.facts)