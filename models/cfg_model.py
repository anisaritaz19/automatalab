# models/cfg_model.py
"""Representasi struktur data untuk hasil parsing CFG dan simulasi PDA."""


class ParsingResult:
    def __init__(self, success, leftmost_steps, rightmost_steps, tree, pda_trace, grammar_type):
        self.success = success
        self.leftmost_steps = leftmost_steps
        self.rightmost_steps = rightmost_steps
        self.tree = tree
        self.pda_trace = pda_trace
        self.grammar_type = grammar_type

    def to_dict(self):
        return {
            "success": self.success,
            "leftmost_steps": self.leftmost_steps,
            "rightmost_steps": self.rightmost_steps,
            "tree": self.tree,
            "pda_trace": self.pda_trace,
            "grammar_type": self.grammar_type,
        }
