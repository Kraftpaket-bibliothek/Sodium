"""Robustness tests for messy, informal, and everyday plain-English inputs."""

from __future__ import annotations

import unittest

from src.NLP.NLPAlgo.classical_pipeline import ClassicalNLPPipeline
from src.NLP.NLPAlgo.common.logic_types import LogicalOp
from src.NLP.tests.test_logical_pipeline import parse_expression


class PlainEnglishRobustnessTests(unittest.TestCase):
    def setUp(self):
        self.pipeline = ClassicalNLPPipeline()

    def test_what_if_and_if_else_and_otherwise(self):
        what_if = parse_expression("What if the server crashes, the backup starts")
        self.assertEqual(what_if.op, LogicalOp.IMPLIES)

        if_else = parse_expression("If A then B else C")
        self.assertEqual(if_else.op, LogicalOp.AND)
        self.assertEqual(if_else.operands[0].op, LogicalOp.IMPLIES)
        self.assertEqual(if_else.operands[1].op, LogicalOp.IMPLIES)

        otherwise = parse_expression("A, otherwise B")
        self.assertEqual(otherwise.op, LogicalOp.OR)

    def test_whether_unless_either_neither_and_xor(self):
        self.assertEqual(parse_expression("Whether A or B").op, LogicalOp.OR)
        self.assertEqual(parse_expression("whether or not A, B").proposition, "B")
        self.assertEqual(parse_expression("A unless B").op, LogicalOp.OR)
        self.assertEqual(parse_expression("Unless A, B").op, LogicalOp.IMPLIES)
        self.assertEqual(parse_expression("If X then either A or B").op, LogicalOp.IMPLIES)
        self.assertEqual(parse_expression("When X, neither A nor B").op, LogicalOp.IMPLIES)
        self.assertEqual(parse_expression("A xor B").op, LogicalOp.AND)

    def test_typos_broken_contractions_and_conversational_filler(self):
        req = self.pipeline.compile_text(
            "Please make sure that if it rains then the ground gets wet.\n"
            "Basically, it rains.\n"
        )
        self.assertGreaterEqual(len(req.clauses), 2)
        real_vars = [v for v in req.metadata.variable_mapping.values() if not v.startswith("__tseitin_")]
        self.assertEqual(len(real_vars), 2)

        # Apostrophe-free contractions and typos
        neg_req = self.pipeline.compile_text(
            "The server runs.\n"
            "The server doesnt run.\n"
        )
        # "The server runs" and "NOT (the server run)" must share variable ID 1
        self.assertEqual(len(neg_req.metadata.variable_mapping), 1)
        self.assertIn([1, 0], neg_req.clauses)
        self.assertIn([-1, 0], neg_req.clauses)

    def test_modal_and_auxiliary_negations_share_canonical_atom(self):
        req = self.pipeline.compile_text(
            "The engine is running.\n"
            "The engine does not run.\n"
        )
        self.assertEqual(len(req.metadata.variable_mapping), 1)
        self.assertIn([1, 0], req.clauses)
        self.assertIn([-1, 0], req.clauses)

        cant_req = self.pipeline.compile_text(
            "The user can login.\n"
            "The user cant login.\n"
        )
        self.assertEqual(len(cant_req.metadata.variable_mapping), 1)
        self.assertIn([1, 0], cant_req.clauses)
        self.assertIn([-1, 0], cant_req.clauses)

    def test_causal_contrastive_and_lists(self):
        req_list = self.pipeline.compile_text("A, B, and C.")
        self.assertEqual(len(req_list.metadata.variable_mapping), 3)

        req_because = self.pipeline.compile_text("Alarm rings becuase door opens.")
        real_because = [v for v in req_because.metadata.variable_mapping.values() if not v.startswith("__tseitin_")]
        self.assertEqual(len(real_because), 2)

        req_but = self.pipeline.compile_text("System is online, however debug is disabled.")
        real_but = [v for v in req_but.metadata.variable_mapping.values() if not v.startswith("__tseitin_")]
        self.assertEqual(len(real_but), 2)


if __name__ == "__main__":
    unittest.main()
