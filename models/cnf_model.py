# models/cnf_model.py
"""Representasi struktur data untuk hasil konversi CNF & identifikasi Hierarki Chomsky."""


class CNFResult:
    def __init__(self, grammar_type_info, steps, final_grammar):
        self.grammar_type_info = grammar_type_info
        self.steps = steps
        self.final_grammar = final_grammar

    def to_dict(self):
        return {
            "grammar_type_info": self.grammar_type_info,
            "steps": self.steps,
            "final_grammar": self.final_grammar,
        }
