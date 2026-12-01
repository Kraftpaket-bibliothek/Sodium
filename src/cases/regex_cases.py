"""Exhaustive, fault-tolerant regex & surface-form normalizer for plain English.

Every case converts one English logical construction (including informal,
unpunctuated, conversational, or slightly misspelled inputs) into Sodium's
canonical operators: ``NOT``, ``AND``, ``OR``, ``IMPLIES``, and ``IFF``.

The module deliberately preserves text for which no logical construction is
recognized as an atomic proposition, rather than inventing Boolean structure.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Pattern, Union


Replacement = Union[str, Callable[[re.Match[str]], str]]


@dataclass(frozen=True)
class InputCase:
    """One surface-form family and its canonical logical rewrite."""

    name: str
    pattern: Pattern[str]
    replacement: Replacement


def _compile(pattern: str) -> Pattern[str]:
    return re.compile(pattern, re.IGNORECASE)


# ============================================================================
# Stage 1: Messy-English & Typo Pre-Normalization
# ============================================================================

_TYPO_AND_SLANG_CASES: tuple[InputCase, ...] = (
    # Apostrophe-free or broken contractions
    InputCase("broken_dont", _compile(r"\bdon['\s]?t\b"), "do not"),
    InputCase("broken_doesnt", _compile(r"\bdoesn['\s]?t\b"), "does not"),
    InputCase("broken_didnt", _compile(r"\bdidn['\s]?t\b"), "did not"),
    InputCase("broken_cant", _compile(r"\bcan['\s]?t\b"), "cannot"),
    InputCase("broken_cannot_space", _compile(r"\bcan\s+not\b"), "cannot"),
    InputCase("broken_wont", _compile(r"\bwon['\s]?t\b"), "will not"),
    InputCase("broken_isnt", _compile(r"\bisn['\s]?t\b"), "is not"),
    InputCase("broken_arent", _compile(r"\baren['\s]?t\b"), "are not"),
    InputCase("broken_wasnt", _compile(r"\bwasn['\s]?t\b"), "was not"),
    InputCase("broken_werent", _compile(r"\bweren['\s]?t\b"), "were not"),
    InputCase("broken_hasnt", _compile(r"\bhasn['\s]?t\b"), "has not"),
    InputCase("broken_havent", _compile(r"\bhaven['\s]?t\b"), "have not"),
    InputCase("broken_hadnt", _compile(r"\bhadn['\s]?t\b"), "had not"),
    InputCase("broken_shouldnt", _compile(r"\bshouldn['\s]?t\b"), "should not"),
    InputCase("broken_mustnt", _compile(r"\bmustn['\s]?t\b"), "must not"),
    InputCase("broken_couldnt", _compile(r"\bcouldn['\s]?t\b"), "could not"),
    InputCase("broken_wouldnt", _compile(r"\bwouldn['\s]?t\b"), "would not"),
    InputCase("broken_theres", _compile(r"\bthere['\s]?s\b"), "there is"),
    InputCase("broken_its", _compile(r"\bit['\s]s\b"), "it is"),
    InputCase("broken_thats", _compile(r"\bthat['\s]?s\b"), "that is"),
    InputCase("broken_youre", _compile(r"\byou['\s]?re\b"), "you are"),
    InputCase("broken_were", _compile(r"\bwe['\s]?re\b"), "we are"),
    InputCase("broken_theyre", _compile(r"\bthey['\s]?re\b"), "they are"),
    InputCase("broken_im", _compile(r"\bi'm\b"), "i am"),
    InputCase("broken_hes", _compile(r"\bhe's\b"), "he is"),
    InputCase("broken_shes", _compile(r"\bshe's\b"), "she is"),
    InputCase("broken_aint", _compile(r"\bain['\s]?t\b"), "is not"),
    InputCase("broken_ive", _compile(r"\bi've\b"), "i have"),
    InputCase("broken_youve", _compile(r"\byou['\s]?ve\b"), "you have"),
    InputCase("broken_weve", _compile(r"\bwe've\b"), "we have"),
    InputCase("broken_theyve", _compile(r"\bthey've\b"), "they have"),
    InputCase("broken_ill", _compile(r"\bi'll\b"), "i will"),
    InputCase("broken_youll", _compile(r"\byou'll\b"), "you will"),
    InputCase("broken_well", _compile(r"\bwe'll\b"), "we will"),
    InputCase("broken_theyll", _compile(r"\bthey'll\b"), "they will"),
    InputCase("broken_itll", _compile(r"\bit'll\b"), "it will"),
    # Common misspellings of logical keywords
    InputCase("typo_because", _compile(r"\b(?:becuase|becouse|becasue|becos|bcz|cuz)\b"), "because"),
    InputCase("typo_whether", _compile(r"\b(?:wether|wheather|wheter)\b"), "whether"),
    InputCase("typo_neither", _compile(r"\b(?:niether|neithr)\b"), "neither"),
    InputCase("typo_either", _compile(r"\b(?:eithr|eiter)\b"), "either"),
    InputCase("typo_otherwise", _compile(r"\b(?:othrwise|otherwize|othewise)\b"), "otherwise"),
    InputCase("typo_unless", _compile(r"\b(?:unles|unles+s)\b"), "unless"),
    InputCase("typo_until", _compile(r"\buntill\b"), "until"),
    InputCase("typo_implies", _compile(r"\b(?:implis|implys|implie)\b"), "implies"),
    InputCase("typo_then", _compile(r"\bthn\b"), "then"),
    InputCase("typo_when", _compile(r"\bwhn\b"), "when"),
    InputCase("typo_iff", _compile(r"\bifff+\b"), "iff"),
    InputCase("typo_therefore", _compile(r"\b(?:therefor|therfore)\b"), "therefore"),
    InputCase("typo_however", _compile(r"\bhowevr\b"), "however"),
    # Conversational lead-ins & sentence-initial discourse markers
    InputCase(
        "leading_conversational_filler",
        _compile(
            r"^\s*(?:please\s+|kindly\s+|note\s+(?:that\s+)?|remember\s+(?:that\s+)?|"
            r"make\s+sure\s+(?:that\s+)?|ensure\s+(?:that\s+)?|verify\s+(?:that\s+)?|"
            r"check\s+(?:that\s+)?|know\s+(?:that\s+)?|notice\s+(?:that\s+)?|"
            r"basically[,\s]+|actually[,\s]+|in\s+general[,\s]+|obviously[,\s]+|"
            r"clearly[,\s]+|of\s+course[,\s]+|"
            r"however[,\s]+|moreover[,\s]+|furthermore[,\s]+|nevertheless[,\s]+|"
            r"nonetheless[,\s]+|therefore[,\s]+|thus[,\s]+|hence[,\s]+|"
            r"consequently[,\s]+|meanwhile[,\s]+|additionally[,\s]+|also[,\s]+)+"
        ),
        "",
    ),
    InputCase(
        "empty_dangling_pronoun",
        _compile(r"^\s*(?:that|this|it)\s*$"),
        "",
    ),
    InputCase(
        "leading_constraint_label",
        _compile(r"^\s*(?:constraint|condition|requirement|axiom|fact|premise|assertion)\s*\d*\s*[:.-]\s*"),
        "",
    ),
    # Trailing polite filler
    InputCase(
        "trailing_filler",
        _compile(r"\s*,?\s*\b(?:please|for\s+sure|obviously|as\s+well)\s*$"),
        "",
    ),
    # Assertion modal wrappers ("X must hold", "X is true", "X does not hold")
    InputCase(
        "modal_does_not_hold",
        _compile(r"^\s*(.+?)\s+\b(?:does|do|did|must|should|cannot|can|will)\s+not\s+(?:be\s+true|hold|apply|occur)\s*$"),
        lambda m: f"NOT ({m.group(1)})",
    ),
    InputCase(
        "modal_must_be_true_or_hold",
        _compile(r"\s+\b(?:must|should|has\s+to|have\s+to|needs\s+to|ought\s+to)\s+(?:be\s+true|holds?|apply|occur|be\s+the\s+case)\b"),
        "",
    ),
    InputCase(
        "modal_is_true_suffix",
        _compile(r"\s+\b(?:is\s+true|is\s+the\s+case|holds\s+true|holds)\b"),
        "",
    ),
    InputCase(
        "modal_must_not_hold",
        _compile(r"^\s*(.+?)\s+\bcannot\s+(?:be\s+true|hold|apply|occur)\s*$"),
        lambda m: f"NOT ({m.group(1)})",
    ),
    InputCase(
        "modal_must_verb",
        _compile(r"\b(?:must|has\s+to|have\s+to|needs\s+to|ought\s+to)\s+not\s+be\b"),
        "is not",
    ),
    InputCase(
        "modal_must_be",
        _compile(r"\b(?:must|has\s+to|have\s+to|needs\s+to|ought\s+to|should)\s+be\b"),
        "is",
    ),
    InputCase(
        "modal_cannot_be",
        _compile(r"\bcannot\s+be\b"),
        "is not",
    ),
    # Normalize "X is not false" -> "X"
    InputCase(
        "double_neg_is_not_false",
        _compile(r"^\s*(.+?)\s+\bis\s+not\s+false\s*$"),
        lambda m: m.group(1),
    ),
    # "it is true that X" / "the fact that X"
    InputCase(
        "it_is_true_that",
        _compile(r"\b(?:it\s+is\s+true\s+that|it\s+is\s+the\s+case\s+that)\s+"),
        "",
    ),
    # "never A" / "do not A" at start of sentence (e.g. "Never deploy without tests")
    InputCase(
        "leading_never",
        _compile(r"^\s*never\s+(.+?)\s*$"),
        lambda m: f"NOT ({m.group(1)})",
    ),
)


# ============================================================================
# Stage 2: Structural & Multi-Clause Logical Rewrites (Iterative)
# ============================================================================

INPUT_CASES: tuple[InputCase, ...] = (
    # --- Punctuation and explicit conditional forms ---
    InputCase(
        "if_then_comma",
        _compile(r",\s*(?=\bthen\b)"),
        " ",
    ),
    # --- IF-THEN-ELSE / OTHERWISE (supports missing comma before else & else-if chains) ---
    InputCase(
        "if_then_else_full",
        _compile(r"^\s*(?:if|when|whenever|what\s+if|suppose(?:\s+that)?|assuming(?:\s+that)?)\s+(.+?)\s*(?:,\s*|\s+)then\s+(.+?)\s*(?:,\s*|\s+)(?:else|otherwise)\s+(.+?)\s*$"),
        lambda m: f"(IF {m.group(1)} THEN {m.group(2)}) AND (IF NOT ({m.group(1)}) THEN ({m.group(3)}))",
    ),
    InputCase(
        "if_comma_else",
        _compile(r"^\s*(?:if|when|whenever|what\s+if|suppose(?:\s+that)?|assuming(?:\s+that)?)\s+(.+?)\s*,\s*(.+?)\s*(?:,\s*|\s+)(?:else|otherwise)\s+(.+?)\s*$"),
        lambda m: f"(IF {m.group(1)} THEN {m.group(2)}) AND (IF NOT ({m.group(1)}) THEN ({m.group(3)}))",
    ),
    # --- "WHAT IF", "SUPPOSE", "LET'S SAY", "IN CASE" conditionals ---
    InputCase(
        "what_if_then_conditional",
        _compile(r"^\s*(?:what\s+if|suppose(?:\s+that)?|let'?s\s+say(?:\s+that)?|say(?:\s+that)?|in\s+case(?:\s+that)?|in\s+the\s+event\s+(?:that\s+)?)\s+(.+?)\s*,?\s+\bthen\b\s+(.+?)\s*$"),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    InputCase(
        "what_if_comma_conditional",
        _compile(r"^\s*(?:what\s+if|suppose(?:\s+that)?|let'?s\s+say(?:\s+that)?|in\s+case(?:\s+that)?|in\s+the\s+event\s+(?:that\s+)?)\s+(.+?)\s*,\s*(.+?)\s*$"),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    InputCase(
        "what_if_standalone",
        _compile(r"^\s*what\s+if\s+(.+?)\s*$"),
        lambda m: m.group(1),
    ),
    # --- Messy comma-less / then-less English conditional: "If it rains the ground gets wet" ---
    InputCase(
        "if_comma_conditional",
        _compile(r"^\s*if\s+(?!.*\bthen\b)(.+?)\s*,\s*(.+?)\s*$"),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    InputCase(
        "if_messy_no_comma_verb_boundary",
        _compile(
            r"^\s*if\s+(?!.*\bthen\b)(.+?\b(?:rains?|snows?|crashes?|fails?|starts?|stops?|runs?|opens?|closes?|"
            r"happens?|occurs?|holds?|works?|breaks?|exists?|succeeds?|connects?|disconnects?|"
            r"is\s+(?:up|down|on|off|open|closed|true|false|ready|active|enabled|disabled|running|connected|empty|full)))\s+"
            r"([A-Za-z0-9_]+\b.+?)\s*$"
        ),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    # --- "WHEN / WHENEVER / PROVIDED THAT / AS LONG AS / GIVEN THAT" ---
    InputCase(
        "when_then_conditional",
        _compile(r"^\s*(?:when|whenever)\s+(.+?)\s*,?\s+then\s+(.+?)\s*$"),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    InputCase(
        "provided_that_then_conditional",
        _compile(r"^\s*(?:provided\s+that|provided|on\s+condition\s+that)\s+(.+?)\s*,?\s+then\s+(.+?)\s*$"),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    InputCase(
        "as_long_as_conditional",
        _compile(r"^\s*(?:as\s+long\s+as|so\s+long\s+as)\s+(.+?)\s*,?\s+(.+?)\s*$"),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    InputCase(
        "given_that_conditional",
        _compile(r"^\s*(?:given|assuming)\s+(?:that\s+)?(.+?)\s*,\s*(.+?)\s*$"),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    InputCase(
        "when_comma_conditional",
        _compile(r"^\s*(?:when|whenever)\s+(.+?)\s*,\s*(.+?)\s*$"),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    InputCase(
        "provided_that_comma_conditional",
        _compile(r"^\s*(?:provided\s+that|provided|on\s+condition\s+that)\s+(.+?)\s*,\s*(.+?)\s*$"),
        lambda m: f"IF {m.group(1)} THEN {m.group(2)}",
    ),
    # --- "UNLESS" (leading and inline) ---
    InputCase(
        "leading_unless_conditional",
        _compile(r"^\s*unless\s+(.+?)\s*,\s*(.+?)\s*$"),
        lambda m: f"IF NOT ({m.group(1)}) THEN {m.group(2)}",
    ),
    InputCase(
        "unless_disjunction",
        _compile(r"^\s*(.+?)\s+\b(?:unless|except\s+when|except\s+if)\b\s+(.+?)\s*$"),
        lambda m: f"({m.group(1)}) OR ({m.group(2)})",
    ),
    # --- "WHETHER ... OR ..." & "WHETHER OR NOT" ---
    InputCase(
        "whether_or_not_leading",
        _compile(r"^\s*whether\s+or\s+not\s+(.+?)\s*,\s*(.+?)\s*$"),
        lambda m: f"{m.group(2)}",
    ),
    InputCase(
        "whether_or_not_trailing",
        _compile(r"^\s*(.+?)\s*(?:,\s*|\s+)(?:regardless\s+of\s+)?whether\s+or\s+not\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)}",
    ),
    InputCase(
        "whether_a_or_not",
        _compile(r"^\s*(.+?)\s*(?:,\s*|\s+)(?:regardless\s+of\s+)?whether\s+(.+?)\s+or\s+not\s*$"),
        lambda m: f"{m.group(1)}",
    ),
    InputCase(
        "whether_a_or_b",
        _compile(r"\bwhether\s+([^,.;()]+?)\s+\bor\b\s+([^,.;()]+?)(?=\s*(?:[,.;)]|$))"),
        lambda m: f"(({m.group(1)}) OR ({m.group(2)}))",
    ),
    InputCase(
        "whether_or_not_standalone",
        _compile(r"^\s*whether\s+or\s+not\s+(.+?)\s*$"),
        lambda m: f"(({m.group(1)}) OR NOT ({m.group(1)}))",
    ),
    # --- Implication & Equivalence ---
    InputCase(
        "if_and_only_if_equivalence",
        _compile(r"^\s*(.+?)\s+\bif\s+and\s+only\s+if\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)} IFF {m.group(2)}",
    ),
    InputCase(
        "only_if_implication",
        _compile(r"^\s*(.+?)\s+\bonly\s+if\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)} IMPLIES {m.group(2)}",
    ),
    InputCase(
        "only_when_implication",
        _compile(r"^\s*(.+?)\s+\bonly\s+when\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)} IMPLIES {m.group(2)}",
    ),
    InputCase(
        "requires_or_depends_on_implication",
        _compile(r"^\s*(.+?)\s+\b(?:requires?|depends\s+on|needs|means|causes|leads\s+to|results\s+in|triggers?)\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)} IMPLIES {m.group(2)}",
    ),
    InputCase(
        "entails_or_guarantees_implication",
        _compile(r"^\s*(.+?)\s+\b(?:entails?|guarantees?|ensures?)\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)} IMPLIES {m.group(2)}",
    ),
    InputCase(
        "sufficient_for_implication",
        _compile(r"^\s*(.+?)\s+\bis\s+sufficient\s+for\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)} IMPLIES {m.group(2)}",
    ),
    InputCase(
        "necessary_for_implication",
        _compile(r"^\s*(.+?)\s+\bis\s+necessary\s+for\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(2)} IMPLIES {m.group(1)}",
    ),
    # Causal: "because A, B" / "B because A" / "A so B" / "A therefore B"
    InputCase(
        "because_leading",
        _compile(r"^\s*(?:because|since)\s+(.+?)\s*,\s*(.+?)\s*$"),
        lambda m: f"({m.group(1)}) AND (IF {m.group(1)} THEN {m.group(2)})",
    ),
    InputCase(
        "because_trailing",
        _compile(r"^\s*(.+?)\s+\bbecause\b\s+(.+?)\s*$"),
        lambda m: f"({m.group(2)}) AND (IF {m.group(2)} THEN {m.group(1)})",
    ),
    InputCase(
        "therefore_so_consequence",
        _compile(r"^\s*(.+?)\s*(?:,\s*|\s+)\b(?:therefore|thus|hence|consequently|so)\b\s+(.+?)\s*$"),
        lambda m: f"({m.group(1)}) AND (IF {m.group(1)} THEN {m.group(2)})",
    ),
    # Trailing conditionals (only when no IF/THEN/IFF is already present)
    InputCase(
        "consequent_if_antecedent",
        _compile(r"^(?!.*\b(?:if|then|iff)\b.*\b(?:if|then|iff)\b)\s*(?!if\b|what\s+if\b|as\s+if\b|even\s+if\b)(.+?)\s+\bif\b\s+(.+?)\s*$"),
        lambda m: f"IF {m.group(2)} THEN {m.group(1)}",
    ),
    InputCase(
        "consequent_when_antecedent",
        _compile(r"^(?!.*\b(?:then|iff)\b)\s*(.+?)\s+\b(?:when|whenever|provided\s+that|given\s+that|assuming\s+that|in\s+case)\b\s+(.+?)\s*$"),
        lambda m: f"IF {m.group(2)} THEN {m.group(1)}",
    ),
    # --- Equivalence ---
    InputCase(
        "exactly_when_equivalence",
        _compile(r"^\s*(.+?)\s+\b(?:exactly\s+when|just\s+when|is\s+equivalent\s+to|same\s+as)\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)} IFF {m.group(2)}",
    ),
    InputCase(
        "necessary_and_sufficient_equivalence",
        _compile(r"^\s*(.+?)\s+\bis\s+necessary\s+and\s+sufficient\s+for\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)} IFF {m.group(2)}",
    ),
    # --- Exception and incompatible-state forms ---
    InputCase(
        "prevents_or_excludes_implication",
        _compile(r"^\s*(.+?)\s+\b(?:prevents?|excludes?|forbids?|prohibits?|blocks?|stops?)\b\s+(.+?)\s*$"),
        lambda m: f"{m.group(1)} IMPLIES NOT ({m.group(2)})",
    ),
    InputCase(
        "incompatible_with_negated_conjunction",
        _compile(r"^\s*(.+?)\s+\b(?:is\s+|are\s+)?(?:incompatible\s+with|mutually\s+exclusive\s+with|cannot\s+coexist\s+with)\b\s+(.+?)\s*$"),
        lambda m: f"NOT ({m.group(1)} AND {m.group(2)})",
    ),
    # --- Oxford comma & list conjunctions / disjunctions ---
    InputCase(
        "oxford_comma_and",
        _compile(r",\s+and\b"),
        " AND",
    ),
    InputCase(
        "oxford_comma_or",
        _compile(r",\s+or\b"),
        " OR",
    ),
    # --- Conjunction & contrastive forms (inline-safe) ---
    InputCase(
        "as_well_as_conjunction",
        _compile(r"\bas\s+well\s+as\b"),
        " AND ",
    ),
    InputCase(
        "and_also_conjunction",
        _compile(r"\band\s+also\b"),
        " AND ",
    ),
    InputCase(
        "along_with_conjunction",
        _compile(r"\balong\s+with\b"),
        " AND ",
    ),
    InputCase(
        "in_addition_to_conjunction",
        _compile(r"\bin\s+addition\s+to\b"),
        " AND ",
    ),
    InputCase(
        "not_both_negated_conjunction",
        _compile(r"\bnot\s+both\s+([^,.;()]+?)\s+\band\b\s+([^,.;()]+?)(?=\s*(?:[,.;)]|$|\bthen\b|\band\b|\bor\b))"),
        lambda m: f"NOT (({m.group(1)}) AND ({m.group(2)}))",
    ),
    InputCase(
        "or_but_not_both_exclusive_or",
        _compile(r"^\s*(.+?)\s+or\s+(.+?)\s*,?\s*but\s+not\s+both\s*$"),
        lambda m: f"(({m.group(1)}) OR ({m.group(2)})) AND NOT (({m.group(1)}) AND ({m.group(2)}))",
    ),
    InputCase(
        "xor_operator",
        _compile(r"^\s*(.+?)\s+\b(?:xor|exclusive\s+or)\b\s+(.+?)\s*$"),
        lambda m: f"(({m.group(1)}) OR ({m.group(2)})) AND NOT (({m.group(1)}) AND ({m.group(2)}))",
    ),
    InputCase(
        "both_and_conjunction",
        _compile(r"\bboth\s+([^,.;()]+?)\s+\band\b\s+([^,.;()]+?)(?=\s*(?:[,.;)]|$|\bthen\b))"),
        lambda m: f"(({m.group(1)}) AND ({m.group(2)}))",
    ),
    InputCase(
        "but_not_conjunction",
        _compile(r"^\s*(.+?)\s*,?\s*\bbut\s+not\b\s+(.+?)\s*$"),
        lambda m: f"({m.group(1)}) AND NOT ({m.group(2)})",
    ),
    InputCase(
        "not_only_but_also_conjunction",
        _compile(r"\bnot\s+only\s+([^,.;()]+?)\s*,?\s*\bbut\s+also\b\s+([^,.;()]+?)(?=\s*(?:[,.;)]|$|\bthen\b))"),
        lambda m: f"(({m.group(1)}) AND ({m.group(2)}))",
    ),
    InputCase(
        "contrastive_but_however_yet",
        _compile(r"(?:\s*,\s*|\s+)\b(?:but|however|yet|nevertheless|nonetheless|moreover|furthermore)\b(?:\s*,\s*|\s+)"),
        " AND ",
    ),
    InputCase(
        "although_leading",
        _compile(r"^\s*(?:although|even\s+though|though)\s+(.+?)\s*,\s*(.+?)\s*$"),
        lambda m: f"({m.group(1)}) AND ({m.group(2)})",
    ),
    InputCase(
        "although_inline",
        _compile(r"\b(?:although|even\s+though|though)\b"),
        " AND ",
    ),
    # --- Disjunction and cardinality forms (inline-safe) ---
    InputCase(
        "either_or_disjunction",
        _compile(r"\beither\s+([^,.;()]+?)\s+\bor\b\s+([^,.;()]+?)(?=\s*(?:[,.;)]|$|\bthen\b|\band\b))"),
        lambda m: f"(({m.group(1)}) OR ({m.group(2)}))",
    ),
    InputCase(
        "or_else_disjunction",
        _compile(r"(?:\s*,\s*|\s+)\b(?:or\s+else|otherwise|else)\b(?:\s*,\s*|\s+)"),
        " OR ",
    ),
    InputCase(
        "and_or_disjunction",
        _compile(r"\band\s*/\s*or\b"),
        " OR ",
    ),
    InputCase(
        "at_least_one_disjunction",
        _compile(r"^\s*at\s+least\s+one\s+of\s+(.+?)\s+and\s+(.+?)\s*$"),
        lambda m: f"(({m.group(1)}) OR ({m.group(2)}))",
    ),
    InputCase(
        "one_or_both_disjunction",
        _compile(r"^\s*(?:one\s+or\s+both|either\s+or\s+both)\s+of\s+(.+?)\s+and\s+(.+?)\s*$"),
        lambda m: f"(({m.group(1)}) OR ({m.group(2)}))",
    ),
    InputCase(
        "at_most_one_negated_conjunction",
        _compile(r"^\s*at\s+most\s+one\s+of\s+(.+?)\s+and\s+(.+?)\s*$"),
        lambda m: f"NOT (({m.group(1)}) AND ({m.group(2)}))",
    ),
    InputCase(
        "exactly_one_exclusive_or",
        _compile(r"^\s*(?:exactly\s+one|one\s+but\s+not\s+both)\s+of\s+(.+?)\s+and\s+(.+?)\s*$"),
        lambda m: f"(({m.group(1)}) OR ({m.group(2)})) AND NOT (({m.group(1)}) AND ({m.group(2)}))",
    ),
    # --- Negated pair forms (inline-safe) ---
    InputCase(
        "neither_nor_negated_conjunction",
        _compile(r"\bneither\s+([^,.;()]+?)\s+\bnor\b\s+([^,.;()]+?)(?=\s*(?:[,.;)]|$|\bthen\b|\band\b|\bor\b))"),
        lambda m: f"(NOT ({m.group(1)}) AND NOT ({m.group(2)}))",
    ),
    InputCase(
        "cannot_both_negated_conjunction",
        _compile(r"^\s*(.+?)\s+and\s+(.+?)\s+\bcannot\s+both\b\s+(?:be\s+)?(?:true|occur|hold|apply)\s*$"),
        lambda m: f"NOT (({m.group(1)}) AND ({m.group(2)}))",
    ),
    InputCase(
        "no_negative_assertion",
        _compile(r"^\s*no\s+(.+?)\s*$"),
        lambda m: f"NOT ({m.group(1)})",
    ),
    InputCase(
        "there_is_no_negative_assertion",
        _compile(r"^\s*there\s+(?:is|are)\s+no\s+(.+?)\s*$"),
        lambda m: f"NOT ({m.group(1)})",
    ),
    InputCase(
        "it_is_not_the_case_negative_assertion",
        _compile(r"^\s*(?:it\s+is\s+not\s+the\s+case\s+that|it\s+is\s+not\s+true\s+that|it\s+is\s+false\s+that|not\s+true\s+that)\s+(.+?)\s*$"),
        lambda m: f"NOT ({m.group(1)})",
    ),
    InputCase(
        "false_negative_assertion",
        _compile(r"^\s*(.+?)\s+\bis\s+false\s*$"),
        lambda m: f"NOT ({m.group(1)})",
    ),
)


_QUOTED_SPAN = re.compile(r'"(?:\\.|[^"\\])*"|__MATH_EXPR_\d+__')
_CLAUSE_VERB_HINT = re.compile(
    r"\b(?:is|are|was|were|has|have|had|can|will|must|should|would|could|does|do|did|"
    r"runs?|starts?|stops?|crashes?|fails?|opens?|closes?|holds?|works?|exists?|"
    r"occurs?|connects?|disconnects?|rains?|snows?|enabled|disabled|active|down|up)\b",
    re.IGNORECASE,
)


def _rewrite_if_else_chains(text: str) -> str:
    """Recursively rewrites 'if A then B else if C then D else E' chains."""
    m = re.match(
        r"^\s*(?:if|when|whenever|what\s+if|suppose(?:\s+that)?|assuming(?:\s+that)?)\s+(.+?)\s*(?:,\s*|\s+)then\s+(.+?)\s*(?:,\s*|\s+)(?:else|otherwise)\s+(.+?)\s*$",
        text,
        re.IGNORECASE,
    )
    if not m:
        m = re.match(
            r"^\s*(?:if|when|whenever|what\s+if|suppose(?:\s+that)?|assuming(?:\s+that)?)\s+(.+?)\s*,\s*(.+?)\s*(?:,\s*|\s+)(?:else|otherwise)\s+(.+?)\s*$",
            text,
            re.IGNORECASE,
        )
    if not m:
        return text
    cond, then_part, else_part = m.group(1), m.group(2), m.group(3)
    rewritten_else = _rewrite_if_else_chains(else_part)
    return f"(IF {cond} THEN ({then_part})) AND (IF NOT ({cond}) THEN ({rewritten_else}))"


def _split_comma_run_ons(text: str) -> str:
    """Converts comma-separated independent clauses into AND when both sides contain verbs."""
    if "," not in text or "(" in text or ")" in text:
        return text
    if re.search(r"\b(?:if|then|iff|implies)\b", text, re.IGNORECASE):
        return text
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if len(parts) >= 2 and all(_CLAUSE_VERB_HINT.search(p) for p in parts):
        return " AND ".join(f"({p})" for p in parts)
    return text


def _normalize_unquoted_segment(segment: str) -> str:
    normalized = re.sub(r"[ \t\r\f\v]+", " ", segment)
    for case in _TYPO_AND_SLANG_CASES:
        normalized = case.pattern.sub(case.replacement, normalized)

    normalized = _rewrite_if_else_chains(normalized)

    # Bounded fixed-point rewriting so nested clauses (e.g. "If A, then either B or C")
    # and chained plain-English constructs converge cleanly.
    for _ in range(6):
        prev = normalized
        for case in INPUT_CASES:
            normalized = case.pattern.sub(case.replacement, normalized)
        if normalized == prev:
            break

    normalized = _split_comma_run_ons(normalized)
    return normalized.strip()


def normalize_input_cases(text: str) -> str:
    """Apply recognized cases while preserving quoted propositions and math placeholders verbatim."""
    if not isinstance(text, str) or not text:
        return text

    text = text.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")

    protected_spans: list[tuple[str, str]] = []

    def protect(match: re.Match[str]) -> str:
        marker = f"\uE000SODIUM_CASE_QUOTE_{len(protected_spans)}\uE001"
        while marker in text:
            marker += "_"
        protected_spans.append((marker, match.group(0)))
        return marker

    protected = _QUOTED_SPAN.sub(protect, text)
    normalized = _normalize_unquoted_segment(protected)
    for marker, value in protected_spans:
        normalized = normalized.replace(marker, value)
    return normalized
