"""Deterministic proposition identity resolution for the logical compiler."""

from __future__ import annotations

import re
from typing import Dict, Iterable, Optional, Tuple

from .domain_matrix import DynamicDomainMatrix
from ..tokenization_normalization.lemmatizer import LogicLemmatizer


_MATH_CHARS = set("=<>+*≤≥≠!")
_STOP_ARTICLES = {"the", "a", "an"}
_MODAL_AUXILIARIES = {"can", "will", "must", "should", "would", "could", "does", "do", "did"}
_COPULAS = {"is", "are", "was", "were"}
_NON_VERB_WORDS = {"red", "bed", "led", "fed", "yes", "this", "his", "its", "bus", "gas", "status", "always", "class", "less", "plus", "thus"}
_LEMMATIZER = LogicLemmatizer()


class EntityResolutionError(ValueError):
    """Raised when a proposition cannot be assigned a valid canonical identity."""


class EntityResolver:
    """Assigns exact, stable IDs; supported by DynamicDomainMatrix for multi-dimensional grounding."""

    def __init__(self, matrix: Optional[DynamicDomainMatrix] = None):
        self.matrix = matrix if matrix is not None else DynamicDomainMatrix(columns=["State"])
        self.canonical_entities: Dict[str, int] = {}
        self.var_names: Dict[int, str] = {}

    @staticmethod
    def canonical_key(entity_name: str) -> str:
        if not isinstance(entity_name, str):
            raise EntityResolutionError("Proposition names must be strings.")
        name = " ".join(entity_name.split())
        if not name:
            raise EntityResolutionError("Proposition names cannot be empty.")
        folded = name.casefold()

        # Preserve mathematical expressions and single-token symbols verbatim
        if any(ch in _MATH_CHARS for ch in folded) or " " not in folded:
            return folded

        words = folded.split()
        # Strip leading articles when at least one content word remains
        while len(words) > 1 and words[0] in _STOP_ARTICLES:
            words.pop(0)

        # Normalize progressive copula + -ing ("the engine is running" -> "engine run")
        # and modal auxiliaries ("user can login" -> "user login")
        normalized_words = []
        i = 0
        while i < len(words):
            w = words[i]
            if (
                w in _COPULAS
                and i + 1 < len(words)
                and words[i + 1].endswith("ing")
                and len(words[i + 1]) > 4
            ):
                normalized_words.append(_LEMMATIZER.lemmatize_word(words[i + 1], pos="v"))
                i += 2
                continue
            if w in _MODAL_AUXILIARIES and i > 0 and i + 1 < len(words):
                i += 1
                continue
            # Lemmatize trailing/inflected verbs (e.g. "runs" -> "run", "opened" -> "open")
            if i > 0 and w in _LEMMATIZER.VERB_LEMMAS:
                normalized_words.append(_LEMMATIZER.VERB_LEMMAS[w])
            elif (
                i > 0
                and w not in _NON_VERB_WORDS
                and len(w) > 4
                and (w.endswith("ed") or (w.endswith("s") and not w.endswith("ss") and not w.endswith("us")))
            ):
                normalized_words.append(_LEMMATIZER.lemmatize_word(w, pos="v"))
            else:
                normalized_words.append(w)
            i += 1

        return " ".join(normalized_words) if normalized_words else folded

    def _parse_coordinate(self, name: str) -> Optional[Tuple[str, int]]:
        clean = " ".join(name.strip().split())
        for prop_key, row_idx in self.matrix.row_by_key.items():
            prop_name = self.matrix.row_names[row_idx]
            pattern = rf"^{re.escape(prop_name)}(?:\s+(?:is\s+in|in|at)\s+|[_\s]+)(.+)$"
            m = re.match(pattern, clean, re.IGNORECASE)
            if m:
                col_part = m.group(1).strip().replace("_", " ")
                for col_idx, col_name in enumerate(self.matrix.columns, start=1):
                    if (
                        col_part.casefold() == col_name.casefold()
                        or col_part == str(col_idx)
                        or col_part.casefold().endswith(f" {col_idx}")
                        or col_part.casefold() == f"module {col_idx}"
                        or col_part.casefold() == f"house {col_idx}"
                    ):
                        return prop_name, col_idx
        return None

    def resolve_many(self, entity_names: Iterable[str]) -> Tuple[Dict[str, int], Dict[str, str]]:
        """Assigns IDs in canonical lexical order, independent of rule order."""
        names_by_key: Dict[str, str] = {}
        raw_by_key: Dict[str, str] = {}
        for name in entity_names:
            key = self.canonical_key(name)
            names_by_key.setdefault(key, key)
            raw_by_key.setdefault(key, name)

        # If a multi-dimensional matrix is active, use coordinate allocation
        if self.matrix.num_cols > 1 or self.matrix.num_rows > 0:
            self.canonical_entities = {}
            for key in sorted(names_by_key):
                raw_name = raw_by_key[key]
                coord = self._parse_coordinate(raw_name)
                if coord is not None:
                    prop_name, col_idx = coord
                    row_idx = self.matrix.register_property(prop_name)
                    self.canonical_entities[key] = self.matrix.var_id_by_row(row_idx, col_idx)
                else:
                    row_idx = self.matrix.register_property(names_by_key[key])
                    self.canonical_entities[key] = self.matrix.var_id_by_row(row_idx, 1)
            return dict(self.canonical_entities), self.matrix.get_variable_mapping()

        self.canonical_entities = {}
        self.var_names = {}
        for var_id, key in enumerate(sorted(names_by_key), start=1):
            self.canonical_entities[key] = var_id
            self.var_names[var_id] = " ".join(raw_by_key[key].split()).casefold()
        return dict(self.canonical_entities), self.get_variable_mapping()

    def get_or_register_variable(self, entity_name: str) -> int:
        key = self.canonical_key(entity_name)
        if self.matrix.num_cols > 1:
            row_idx = self.matrix.register_property(entity_name)
            return self.matrix.var_id_by_row(row_idx, 1)

        if key not in self.canonical_entities:
            var_id = len(self.canonical_entities) + 1
            self.canonical_entities[key] = var_id
            self.var_names[var_id] = key
        return self.canonical_entities[key]

    def get_variable_mapping(self) -> Dict[str, str]:
        if self.matrix.num_cols > 1 or self.matrix.num_rows > 0:
            return self.matrix.get_variable_mapping()
        return {str(var_id): name for var_id, name in self.var_names.items()}


# Compatibility for callers that imported the former class name. Resolution is
# exact and deterministic.
EntityDistanceMatcher = EntityResolver
