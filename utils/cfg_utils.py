# utils/cfg_utils.py
"""
Modul utilitas untuk Context Free Grammar (CFG), parsing, derivasi,
parse tree, dan simulasi stack Pushdown Automata (PDA).

Format input grammar (teks, satu produksi per baris):
    S -> a S b | ε
    A -> a A | b

Simbol non-terminal = huruf besar tunggal (A-Z), boleh diikuti digit,
contoh: S, A, B, S1. Simbol terminal = selain itu (huruf kecil, angka, simbol).
Epsilon dapat ditulis sebagai: eps, epsilon, ε, atau e (dikenali khusus).
"""
import itertools

EPSILON = "ε"
EPSILON_ALIASES = {"eps", "epsilon", "e", "ε", "lambda", "λ"}


class GrammarError(Exception):
    pass


class TreeNode:
    def __init__(self, symbol):
        self.symbol = symbol
        self.children = []

    def to_dict(self):
        return {"symbol": self.symbol, "children": [c.to_dict() for c in self.children]}


def parse_grammar_text(text):
    """
    Parsing teks grammar menjadi dict: { 'S': [['a','S','b'], ['ε']], ... }
    Mengembalikan (productions, start_symbol, nonterminals, terminals)
    """
    productions = {}
    start_symbol = None
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    if not lines:
        raise GrammarError("Grammar tidak boleh kosong.")

    for ln in lines:
        if "->" not in ln:
            raise GrammarError(f"Baris tidak valid (tidak ada '->'): {ln}")
        lhs, rhs = ln.split("->", 1)
        lhs = lhs.strip()
        if not _is_nonterminal(lhs):
            raise GrammarError(f"Ruas kiri '{lhs}' harus berupa non-terminal (huruf besar).")
        if start_symbol is None:
            start_symbol = lhs
        alternatives = rhs.split("|")
        productions.setdefault(lhs, [])
        for alt in alternatives:
            symbols = _tokenize_rhs(alt.strip())
            productions[lhs].append(symbols)

    nonterminals = set(productions.keys())
    terminals = set()
    for lhs, alts in productions.items():
        for alt in alts:
            for sym in alt:
                if sym != EPSILON and not _is_nonterminal(sym):
                    terminals.add(sym)

    return productions, start_symbol, nonterminals, terminals


def _is_nonterminal(sym):
    return len(sym) > 0 and sym[0].isalpha() and sym[0].isupper()


def _tokenize_rhs(rhs):
    """Tokenisasi ruas kanan produksi menjadi list simbol, dipisah spasi.
    Jika tidak ada spasi, tokenisasi per-karakter kecuali huruf besar diikuti digit dianggap satu non-terminal."
    """
    rhs = rhs.strip()
    if rhs == "" or rhs.lower() in EPSILON_ALIASES:
        return [EPSILON]
    if " " in rhs:
        tokens = rhs.split()
        return [EPSILON if t.lower() in EPSILON_ALIASES else t for t in tokens]
    # tokenisasi per karakter, gabungkan non-terminal + digit berikutnya
    tokens = []
    i = 0
    while i < len(rhs):
        c = rhs[i]
        if c.isalpha() and c.isupper():
            j = i + 1
            while j < len(rhs) and rhs[j].isdigit():
                j += 1
            tokens.append(rhs[i:j])
            i = j
        else:
            tokens.append(c)
            i += 1
    return tokens


def identify_grammar_type(productions):
    """
    Mengidentifikasi tipe grammar berdasarkan Hierarki Chomsky:
    Type 3 (Reguler): A -> aB | a | ε   (right-linear) atau A -> Ba | a | ε (left-linear)
    Type 2 (Context-Free): A -> (gamma), ruas kiri satu non-terminal
    Type 1 (Context-Sensitive): |ruas kiri| <= |ruas kanan| (kecuali S->eps)
    Type 0 (Unrestricted): selain di atas
    Karena parser ini hanya menerima ruas kiri 1 non-terminal (format CFG),
    hasil pengecekan akan selalu minimal Type 2, kecuali terdeteksi pola non-reguler.
    """
    is_right_linear = True
    is_left_linear = True

    for lhs, alts in productions.items():
        for alt in alts:
            if alt == [EPSILON]:
                continue
            nts = [s for s in alt if _is_nonterminal(s)]
            if len(nts) > 1:
                is_right_linear = False
                is_left_linear = False
                continue
            if len(nts) == 1:
                if alt[-1] not in nts:
                    is_right_linear = False
                if alt[0] not in nts:
                    is_left_linear = False

    if is_right_linear or is_left_linear:
        return {
            "type": 3,
            "name": "Tipe 3 - Reguler (Regular Grammar)",
            "description": "Semua produksi berbentuk A -> aB, A -> a, atau A -> ε "
                            "(right-linear) / A -> Ba, A -> a (left-linear)."
        }
    return {
        "type": 2,
        "name": "Tipe 2 - Bebas Konteks (Context-Free Grammar)",
        "description": "Setiap produksi memiliki ruas kiri berupa satu non-terminal tunggal, "
                        "dengan ruas kanan berupa gabungan terminal/non-terminal bebas."
    }


# ---------------------------------------------------------------------------
# Parsing top-down (brute-force / backtracking) untuk derivasi & parse tree
# ---------------------------------------------------------------------------
MAX_DEPTH = 60
MAX_STEPS = 200000


def _expand_leftmost(sentential, productions):
    """Mengembalikan indeks non-terminal paling kiri, atau -1 jika tidak ada."""
    for i, sym in enumerate(sentential):
        if sym in productions:
            return i
    return -1


def _expand_rightmost(sentential, productions):
    for i in range(len(sentential) - 1, -1, -1):
        if sentential[i] in productions:
            return i
    return -1


def _sentential_to_terminals_prefix_ok(sentential, target):
    """Pengecekan cepat: apakah prefix terminal dari sentential form konsisten dengan target string."""
    ti = 0
    for sym in sentential:
        if sym in (EPSILON,):
            continue
        if sym.isupper() and len(sym) >= 1 and sym[0].isupper() and sym[0].isalpha():
            # kemungkinan non-terminal, berhenti cek prefix di sini
            break
        # simbol terminal
        if ti >= len(target) or target[ti:ti + len(sym)] != sym:
            return False
        ti += len(sym)
    return True


def derive_string(productions, start_symbol, target, mode="leftmost", nonterminals=None):
    """
    Mencari derivasi (leftmost/rightmost) yang menghasilkan `target` string
    menggunakan DFS + backtracking dengan pembatasan kedalaman.
    Mengembalikan dict {success, steps: [...], tree: TreeNode/None}
    """
    nonterminals = nonterminals or set(productions.keys())
    target_tokens = list(target)  # per karakter (asumsi terminal 1 karakter, umum di tugas kuliah)

    root = TreeNode(start_symbol)
    steps = []

    node_map = {0: root}  # placeholder, kita gunakan pendekatan list-of-nodes sejajar sentential form

    counter = itertools.count()

    def backtrack(sentential_nodes, depth):
        nxt = next(counter)
        if nxt > MAX_STEPS:
            return False

        sentential_syms = [n.symbol for n in sentential_nodes]
        current_str = "".join(s for s in sentential_syms if s != EPSILON and s not in nonterminals)

        # cek jika semua sudah terminal
        idx_fn = _expand_leftmost if mode == "leftmost" else _expand_rightmost
        idx = idx_fn(sentential_syms, productions)

        if idx == -1:
            # semua terminal, bandingkan
            final_str = "".join(s for s in sentential_syms if s != EPSILON)
            if final_str == target:
                steps.append(final_str if final_str else EPSILON)
                return True
            return False

        if depth > MAX_DEPTH:
            return False

        # quick prune: panjang string terminal sejauh ini tidak boleh melebihi target
        plain_terminals_len = sum(len(s) for s in sentential_syms if s != EPSILON and s not in nonterminals)
        if plain_terminals_len > len(target):
            return False

        node = sentential_nodes[idx]
        lhs = node.symbol
        for alt in productions.get(lhs, []):
            new_children = [TreeNode(s) for s in alt] if alt != [EPSILON] else [TreeNode(EPSILON)]
            node.children = new_children
            new_sentential = sentential_nodes[:idx] + (new_children if alt != [EPSILON] else []) + sentential_nodes[idx + 1:]

            snapshot = "".join(n.symbol for n in new_sentential) if new_sentential else EPSILON
            steps.append(snapshot)

            if backtrack(new_sentential, depth + 1):
                return True

            steps.pop()
            node.children = []

        return False

    success = backtrack([root], 0)
    return {
        "success": success,
        "steps": steps,
        "tree": root.to_dict() if success else None,
    }


# ---------------------------------------------------------------------------
# Simulasi Stack PDA berdasarkan derivasi leftmost (standard CFG->PDA, empty
# stack acceptance, one-state construction)
# ---------------------------------------------------------------------------
def simulate_pda_from_derivation(productions, start_symbol, steps, target):
    """
    Mensimulasikan operasi stack PDA berdasarkan langkah-langkah leftmost
    derivation yang sudah ditemukan. Konstruksi standar CFG->PDA:
    - stack awal: [Z0, S]
    - Jika top stack non-terminal A dan ada input tersisa cocok produksi A->alpha:
        pop A, push alpha (reversed)
    - Jika top stack terminal dan cocok dengan simbol input berikutnya: pop & consume input
    """
    trace = []
    stack = ["Z0", start_symbol]
    trace.append({"stack": list(reversed(stack)), "input_remaining": target, "action": "Inisialisasi stack dengan Z0 dan simbol awal"})

    input_pos = 0
    # gunakan steps (snapshot sentential forms) untuk memandu pilihan produksi yang benar
    prev_form = [start_symbol]

    for snapshot in steps:
        new_form = [] if snapshot == EPSILON else list(_resplit_snapshot(snapshot, productions))
        # cari index yang beda (leftmost non-terminal yang diekspansi)
        # sederhana: cari produksi yang cocok dari prev_form -> new_form
        idx = _expand_leftmost(prev_form, productions)
        if idx == -1:
            break
        lhs = prev_form[idx]
        replaced = new_form[idx: idx + (len(new_form) - len(prev_form) + 1)]
        if replaced == [EPSILON]:
            replaced = []

        # pop lhs dari stack, push replaced (reversed) ke stack
        if stack and stack[-1] == lhs:
            stack.pop()
            for sym in reversed(replaced):
                if sym != EPSILON:
                    stack.append(sym)
            trace.append({
                "stack": list(reversed(stack)),
                "input_remaining": target[input_pos:],
                "action": f"Ekspansi {lhs} -> {' '.join(replaced) if replaced else 'ε'}"
            })

        # pop semua terminal di top stack yang cocok dengan input
        while stack and stack[-1] not in productions and stack[-1] != "Z0":
            top = stack[-1]
            if input_pos < len(target) and target[input_pos:input_pos + len(top)] == top:
                stack.pop()
                input_pos += len(top)
                trace.append({
                    "stack": list(reversed(stack)),
                    "input_remaining": target[input_pos:],
                    "action": f"Match & pop terminal '{top}' dari stack"
                })
            else:
                break

        prev_form = new_form

    accepted = (input_pos == len(target)) and (len(stack) == 1 and stack[0] == "Z0")
    trace.append({
        "stack": list(reversed(stack)),
        "input_remaining": target[input_pos:],
        "action": "String diterima (stack kosong / hanya Z0)" if accepted else "Selesai"
    })
    return {"trace": trace, "accepted": accepted}


def _resplit_snapshot(snapshot, productions):
    """Membantu memecah ulang snapshot string sentential form menjadi list simbol
    dengan mengenali non-terminal (huruf besar + digit opsional)."""
    if snapshot == EPSILON:
        return []
    tokens = []
    i = 0
    while i < len(snapshot):
        c = snapshot[i]
        if c.isalpha() and c.isupper():
            j = i + 1
            while j < len(snapshot) and snapshot[j].isdigit():
                j += 1
            tokens.append(snapshot[i:j])
            i = j
        else:
            tokens.append(c)
            i += 1
    return tokens
