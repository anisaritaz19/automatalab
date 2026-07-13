# utils/cnf_utils.py
"""
Modul utilitas untuk konversi CFG ke Chomsky Normal Form (CNF).
Langkah-langkah standar:
1. Tambah start symbol baru (S0 -> S) agar S tidak muncul di ruas kanan manapun.
2. Eliminasi epsilon production (kecuali S0 -> ε jika ε in L(G)).
3. Eliminasi unit production (A -> B).
4. Eliminasi useless symbols (non-generating & unreachable).
5. Konversi produksi panjang & campuran terminal/non-terminal ke bentuk CNF:
   A -> BC  atau  A -> a
"""
import itertools
from utils.cfg_utils import EPSILON, _is_nonterminal

_new_symbol_counter = itertools.count(0)


def _fresh_nonterminal(existing, prefix="X"):
    i = 0
    while True:
        name = f"{prefix}{i}"
        if name not in existing:
            existing.add(name)
            return name
        i += 1


def deep_copy_productions(productions):
    return {k: [list(alt) for alt in v] for k, v in productions.items()}


def convert_to_cnf(productions, start_symbol):
    """
    Menjalankan seluruh pipeline konversi ke CNF, mengembalikan dict berisi
    grammar pada setiap tahap agar dapat ditampilkan sebagai langkah-langkah.
    """
    steps = {}
    all_nonterminals = set(productions.keys())

    # -------- Step 0: grammar awal --------
    steps["original"] = _format_grammar(productions, start_symbol)

    # -------- Step 1: start symbol baru --------
    new_start = _fresh_nonterminal(all_nonterminals, prefix="S0")
    prod = deep_copy_productions(productions)
    prod[new_start] = [[start_symbol]]
    steps["new_start"] = _format_grammar(prod, new_start)

    # -------- Step 2: eliminasi epsilon production --------
    prod, nullable = _eliminate_epsilon(prod, new_start)
    steps["eliminate_epsilon"] = _format_grammar(prod, new_start)
    steps["nullable_symbols"] = sorted(nullable)

    # -------- Step 3: eliminasi unit production --------
    prod = _eliminate_unit(prod)
    steps["eliminate_unit"] = _format_grammar(prod, new_start)

    # -------- Step 4: eliminasi useless symbol --------
    prod, removed_generating, removed_reachable = _eliminate_useless(prod, new_start)
    steps["eliminate_useless"] = _format_grammar(prod, new_start)
    steps["removed_non_generating"] = sorted(removed_generating)
    steps["removed_unreachable"] = sorted(removed_reachable)

    # -------- Step 5: konversi ke bentuk CNF (TERM + BIN) --------
    prod, term_map = _convert_terminals(prod)
    steps["after_terminal_substitution"] = _format_grammar(prod, new_start)

    prod = _convert_binarize(prod, all_nonterminals)
    steps["final_cnf"] = _format_grammar(prod, new_start)

    return {
        "steps": steps,
        "start_symbol": new_start,
        "final_productions": prod,
    }


def _format_grammar(productions, start_symbol):
    lines = []
    ordered_keys = [start_symbol] + [k for k in productions.keys() if k != start_symbol]
    seen = set()
    for k in ordered_keys:
        if k in seen or k not in productions:
            continue
        seen.add(k)
        alts = productions[k]
        rhs = " | ".join(" ".join(alt) if alt != [EPSILON] else EPSILON for alt in alts)
        lines.append(f"{k} -> {rhs}")
    return lines


def _eliminate_epsilon(productions, start_symbol):
    # cari nullable set
    nullable = set()
    changed = True
    while changed:
        changed = False
        for lhs, alts in productions.items():
            if lhs in nullable:
                continue
            for alt in alts:
                if alt == [EPSILON] or all(s in nullable for s in alt):
                    nullable.add(lhs)
                    changed = True
                    break

    new_prod = {}
    for lhs, alts in productions.items():
        new_alts = set()
        for alt in alts:
            if alt == [EPSILON]:
                continue
            # generate semua kombinasi menghilangkan simbol nullable
            positions = [i for i, s in enumerate(alt) if s in nullable]
            for r in range(len(positions) + 1):
                for combo in itertools.combinations(positions, r):
                    new_alt = [s for i, s in enumerate(alt) if i not in combo]
                    if new_alt:
                        new_alts.add(tuple(new_alt))
        new_prod[lhs] = [list(t) for t in new_alts] if new_alts else []

    # start_symbol boleh tetap menghasilkan epsilon jika awalnya nullable
    if start_symbol in nullable:
        new_prod.setdefault(start_symbol, [])
        new_prod[start_symbol].append([EPSILON])

    # bersihkan lhs tanpa produksi (jangan sampai kosong total)
    for lhs in list(new_prod.keys()):
        if not new_prod[lhs]:
            del new_prod[lhs]

    return new_prod, nullable


def _eliminate_unit(productions):
    new_prod = {lhs: [alt for alt in alts if not (len(alt) == 1 and _is_nonterminal(alt[0]))]
                for lhs, alts in productions.items()}

    for lhs in productions.keys():
        # cari semua unit-closure dari lhs
        visited = set()
        stack = [lhs]
        unit_targets = set()
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            for alt in productions.get(cur, []):
                if len(alt) == 1 and _is_nonterminal(alt[0]):
                    if alt[0] not in visited:
                        stack.append(alt[0])
                        unit_targets.add(alt[0])

        for target in unit_targets:
            for alt in productions.get(target, []):
                if not (len(alt) == 1 and _is_nonterminal(alt[0])):
                    if alt not in new_prod.setdefault(lhs, []):
                        new_prod[lhs].append(alt)

    # bersihkan entri kosong
    for lhs in list(new_prod.keys()):
        if not new_prod[lhs]:
            del new_prod[lhs]
    return new_prod


def _eliminate_useless(productions, start_symbol):
    # 1) hilangkan non-generating symbols (tidak menghasilkan string terminal)
    generating = set()
    changed = True
    while changed:
        changed = False
        for lhs, alts in productions.items():
            if lhs in generating:
                continue
            for alt in alts:
                if all((not _is_nonterminal(s)) or (s in generating) for s in alt):
                    generating.add(lhs)
                    changed = True
                    break

    all_nts = set(productions.keys())
    removed_generating = all_nts - generating

    prod1 = {}
    for lhs, alts in productions.items():
        if lhs not in generating:
            continue
        new_alts = []
        for alt in alts:
            if all((not _is_nonterminal(s)) or (s in generating) for s in alt):
                new_alts.append(alt)
        if new_alts:
            prod1[lhs] = new_alts

    # 2) hilangkan unreachable symbols dari start_symbol
    reachable = set()
    stack = [start_symbol]
    while stack:
        cur = stack.pop()
        if cur in reachable:
            continue
        reachable.add(cur)
        for alt in prod1.get(cur, []):
            for s in alt:
                if _is_nonterminal(s) and s not in reachable:
                    stack.append(s)

    removed_reachable = set(prod1.keys()) - reachable

    prod2 = {lhs: alts for lhs, alts in prod1.items() if lhs in reachable}

    return prod2, removed_generating, removed_reachable


def _convert_terminals(productions):
    """Ganti terminal pada produksi panjang (>1 simbol) dengan non-terminal baru."""
    all_nts = set(productions.keys())
    term_map = {}
    new_prod = deep_copy_productions(productions)

    for lhs, alts in list(new_prod.items()):
        for alt in alts:
            if len(alt) > 1:
                for i, sym in enumerate(alt):
                    if not _is_nonterminal(sym):
                        if sym not in term_map:
                            new_nt = _fresh_nonterminal(all_nts, prefix="T")
                            term_map[sym] = new_nt
                            new_prod[new_nt] = [[sym]]
                        alt[i] = term_map[sym]
    return new_prod, term_map


def _convert_binarize(productions, existing_nts_hint):
    """Pecah produksi dengan >2 simbol di ruas kanan menjadi berpasangan (CNF baku)."""
    all_nts = set(productions.keys()) | set(existing_nts_hint)
    new_prod = {}

    for lhs, alts in productions.items():
        new_prod.setdefault(lhs, [])
        for alt in alts:
            if alt == [EPSILON]:
                new_prod[lhs].append(alt)
                continue
            if len(alt) <= 2:
                new_prod[lhs].append(alt)
            else:
                # A -> X1 X2 X3 ... Xn  =>  A -> X1 Y1, Y1 -> X2 Y2, ..., Y(n-2) -> X(n-1) Xn
                symbols = alt
                current_lhs = lhs
                for i in range(len(symbols) - 2):
                    new_nt = _fresh_nonterminal(all_nts, prefix="Y")
                    new_prod.setdefault(current_lhs, [])
                    new_prod[current_lhs].append([symbols[i], new_nt])
                    current_lhs = new_nt
                new_prod.setdefault(current_lhs, [])
                new_prod[current_lhs].append([symbols[-2], symbols[-1]])
    return new_prod
