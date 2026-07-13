# utils/regex_utils.py
"""
Modul utilitas untuk Regular Expression.
Mendukung operator dasar: | (union), * (kleene star), + (plus),
? (opsional), konkatenasi implisit, dan tanda kurung ( ).

Fitur:
- match_string(): mencocokkan string terhadap regex (via modul `re` Python
  untuk pencocokan cepat & akurat, dibungkus agar hanya operator dasar teori
  bahasa yang didukung).
- regex_to_nfa(): konversi regex ke NFA menggunakan Thompson's Construction.
- nfa_to_right_linear_grammar(): mengubah NFA hasil Thompson's Construction
  menjadi tata bahasa reguler (right linear grammar) yang ekuivalen.
"""
import re as pyre
import itertools


class RegexError(Exception):
    pass


# ---------------------------------------------------------------------------
# 1. Pencocokan string dengan regex (menggunakan library re, full-match)
# ---------------------------------------------------------------------------
def match_string(pattern, test_string):
    try:
        compiled = pyre.compile(f"^(?:{pattern})$")
    except pyre.error as e:
        raise RegexError(f"Regex tidak valid: {e}")
    return bool(compiled.match(test_string))


# ---------------------------------------------------------------------------
# 2. Thompson's Construction: Regex -> NFA
#    Mendukung: literal, '.', '|', '*', '+', '?', '()', konkatenasi implisit
# ---------------------------------------------------------------------------
class NFAState:
    _id_counter = itertools.count()

    def __init__(self):
        self.id = f"n{next(NFAState._id_counter)}"
        self.transitions = {}  # symbol -> list[NFAState]  ('ε' untuk epsilon)

    def add_transition(self, symbol, state):
        self.transitions.setdefault(symbol, []).append(state)


class NFAFragment:
    def __init__(self, start, accept):
        self.start = start
        self.accept = accept


def _tokenize(pattern):
    """Tokenisasi sederhana, mendukung escape dengan backslash."""
    tokens = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if c == "\\" and i + 1 < len(pattern):
            tokens.append(("LITERAL", pattern[i + 1]))
            i += 2
            continue
        if c in "()|*+?":
            tokens.append((c, c))
        elif c == " ":
            pass
        else:
            tokens.append(("LITERAL", c))
        i += 1
    return tokens


def _insert_concat_operator(tokens):
    """Menyisipkan operator konkatenasi eksplisit '.' antara token yang berdekatan."""
    result = []
    for idx, tok in enumerate(tokens):
        result.append(tok)
        if idx + 1 < len(tokens):
            cur_type, _ = tok
            next_type, _ = tokens[idx + 1]
            cur_is_operand_end = cur_type in ("LITERAL", ")", "*", "+", "?")
            next_is_operand_start = next_type in ("LITERAL", "(")
            if cur_is_operand_end and next_is_operand_start:
                result.append((".", "."))
    return result


def _to_postfix(tokens):
    """Shunting-yard: infix -> postfix."""
    precedence = {"|": 1, ".": 2, "*": 3, "+": 3, "?": 3}
    output = []
    stack = []
    for typ, val in tokens:
        if typ == "LITERAL":
            output.append((typ, val))
        elif typ == "(":
            stack.append((typ, val))
        elif typ == ")":
            while stack and stack[-1][0] != "(":
                output.append(stack.pop())
            if not stack:
                raise RegexError("Tanda kurung tidak seimbang.")
            stack.pop()  # buang '('
        else:  # operator
            while (stack and stack[-1][0] != "(" and
                   precedence.get(stack[-1][0], 0) >= precedence.get(typ, 0)):
                output.append(stack.pop())
            stack.append((typ, val))
    while stack:
        top = stack.pop()
        if top[0] == "(":
            raise RegexError("Tanda kurung tidak seimbang.")
        output.append(top)
    return output


def regex_to_nfa(pattern):
    """Mengonversi regex menjadi NFA (Thompson's Construction). Mengembalikan (start, accept, all_states, alphabet)."""
    tokens = _tokenize(pattern)
    if not tokens:
        raise RegexError("Regex kosong.")
    tokens = _insert_concat_operator(tokens)
    postfix = _to_postfix(tokens)

    stack = []
    alphabet = set()

    for typ, val in postfix:
        if typ == "LITERAL":
            s, a = NFAState(), NFAState()
            s.add_transition(val, a)
            alphabet.add(val)
            stack.append(NFAFragment(s, a))
        elif typ == ".":
            f2 = stack.pop()
            f1 = stack.pop()
            f1.accept.add_transition("ε", f2.start)
            stack.append(NFAFragment(f1.start, f2.accept))
        elif typ == "|":
            f2 = stack.pop()
            f1 = stack.pop()
            s, a = NFAState(), NFAState()
            s.add_transition("ε", f1.start)
            s.add_transition("ε", f2.start)
            f1.accept.add_transition("ε", a)
            f2.accept.add_transition("ε", a)
            stack.append(NFAFragment(s, a))
        elif typ == "*":
            f = stack.pop()
            s, a = NFAState(), NFAState()
            s.add_transition("ε", f.start)
            s.add_transition("ε", a)
            f.accept.add_transition("ε", f.start)
            f.accept.add_transition("ε", a)
            stack.append(NFAFragment(s, a))
        elif typ == "+":
            f = stack.pop()
            s, a = NFAState(), NFAState()
            s.add_transition("ε", f.start)
            f.accept.add_transition("ε", f.start)
            f.accept.add_transition("ε", a)
            stack.append(NFAFragment(s, a))
        elif typ == "?":
            f = stack.pop()
            s, a = NFAState(), NFAState()
            s.add_transition("ε", f.start)
            s.add_transition("ε", a)
            f.accept.add_transition("ε", a)
            stack.append(NFAFragment(s, a))
        else:
            raise RegexError(f"Operator tidak dikenal: {typ}")

    if len(stack) != 1:
        raise RegexError("Ekspresi regex tidak valid.")

    frag = stack.pop()

    # Kumpulkan semua state via BFS
    all_states = {}
    queue = [frag.start]
    visited_ids = set()
    while queue:
        st = queue.pop()
        if st.id in visited_ids:
            continue
        visited_ids.add(st.id)
        all_states[st.id] = st
        for sym, targets in st.transitions.items():
            for t in targets:
                if t.id not in visited_ids:
                    queue.append(t)

    return frag.start, frag.accept, all_states, sorted(alphabet)


def nfa_to_mermaid(start, accept, all_states):
    lines = ["flowchart LR"]
    lines.append(f'    START((" ")) -->|start| {start.id}')
    for sid, st in all_states.items():
        if st.id == accept.id:
            lines.append(f'    {sid}(("{sid}"))')
        else:
            lines.append(f'    {sid}("{sid}")')
    merged = {}
    for sid, st in all_states.items():
        for sym, targets in st.transitions.items():
            for t in targets:
                merged.setdefault((sid, t.id), []).append(sym)
    for (frm, to), syms in merged.items():
        lines.append(f'    {frm} -->|"{",".join(syms)}"| {to}')
    lines.append("    classDef final stroke:#00b894,stroke-width:3px;")
    lines.append(f"    class {accept.id} final;")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 3. NFA (hasil Thompson) -> Right Linear Grammar (Tata Bahasa Reguler)
#    Aturan: untuk setiap transisi (A, a, B)  =>  A -> a B
#            jika B adalah accept state       =>  A -> a
#            state awal NFA menjadi simbol awal grammar (S)
#            jika accept state == start state =>  S -> ε
# ---------------------------------------------------------------------------
def nfa_to_right_linear_grammar(start, accept, all_states):
    productions = {}

    def nt_name(state_id):
        return state_id.upper()

    for sid, st in all_states.items():
        A = nt_name(sid)
        productions.setdefault(A, [])
        for sym, targets in st.transitions.items():
            for t in targets:
                B = nt_name(t.id)
                if sym == "ε":
                    # epsilon transition -> unit production
                    productions[A].append(f"{B}")
                else:
                    productions[A].append(f"{sym} {B}")
                    if t.id == accept.id:
                        productions[A].append(f"{sym}")
        if sid == accept.id:
            productions[A].append("ε")

    start_symbol = nt_name(start.id)
    lines = []
    for nt, rules in productions.items():
        marker = " (start)" if nt == start_symbol else ""
        if rules:
            lines.append(f"{nt}{marker} -> " + " | ".join(sorted(set(rules))))
    return {"start_symbol": start_symbol, "productions": lines}
