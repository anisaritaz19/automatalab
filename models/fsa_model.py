# models/fsa_model.py
"""Representasi struktur data untuk hasil simulasi Finite State Automata."""


class FSAResult:
    def __init__(self, accepted, trace, mermaid, automata_type, final_state):
        self.accepted = accepted
        self.trace = trace
        self.mermaid = mermaid
        self.automata_type = automata_type
        self.final_state = final_state

    def to_dict(self):
        return {
            "accepted": self.accepted,
            "trace": self.trace,
            "mermaid": self.mermaid,
            "type": self.automata_type,
            "final_state": self.final_state,
        }
