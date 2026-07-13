# models/regex_model.py
"""Representasi struktur data untuk hasil pemrosesan Regular Expression."""


class RegexResult:
    def __init__(self, pattern, test_results, grammar=None, mermaid=None):
        self.pattern = pattern
        self.test_results = test_results  # list of {"string": str, "matched": bool}
        self.grammar = grammar
        self.mermaid = mermaid

    def to_dict(self):
        return {
            "pattern": self.pattern,
            "test_results": self.test_results,
            "grammar": self.grammar,
            "mermaid": self.mermaid,
        }
