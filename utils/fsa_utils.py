# utils/fsa_utils.py
"""
Modul utilitas untuk simulasi Finite State Automata (DFA & NFA).
Berisi fungsi untuk:
- Validasi definisi automata
- Simulasi DFA (deterministik)
- Simulasi NFA (non-deterministik, termasuk epsilon transition)
- Pembuatan trace perpindahan state
- Pembuatan diagram Mermaid.js untuk visualisasi
"""

EPSILON_SYMBOLS = {"epsilon", "eps", "e", "ε", ""}


def normalize_symbol(sym):
    """Menyamakan format simbol epsilon menjadi 'ε' internal."""
    if sym is None:
        return "ε"
    s = str(sym).strip()
    if s.lower() in EPSILON_SYMBOLS:
        return "ε"
    return s


class AutomataDefinitionError(Exception):
    pass


def parse_automata(data):
    """
    Mem-parsing dan memvalidasi definisi automata dari request JSON.
    Struktur data yang diharapkan:
    {
        "states": ["q0", "q1", "q2"],
        "alphabet": ["a", "b"],
        "transitions": [
            {"from": "q0", "symbol": "a", "to": "q1"},
            ...
        ],
        "start_state": "q0",
        "final_states": ["q2"],
        "input_string": "aab",
        "type": "DFA" | "NFA"
    }
    """
    states = data.get("states", [])
    alphabet = data.get("alphabet", [])
    transitions_raw = data.get("transitions", [])
    start_state = data.get("start_state")
    final_states = data.get("final_states", [])
    input_string = data.get("input_string", "")
    automata_type = data.get("type", "DFA").upper()

    if not states:
        raise AutomataDefinitionError("Himpunan state tidak boleh kosong.")
    if start_state not in states:
        raise AutomataDefinitionError("Start state harus merupakan anggota himpunan state.")
    for fs in final_states:
        if fs not in states:
            raise AutomataDefinitionError(f"Final state '{fs}' tidak terdapat pada himpunan state.")

    # Bangun tabel transisi: dict[(state, symbol)] -> set(states)
    transition_table = {}
    for t in transitions_raw:
        frm = t.get("from")
        sym = normalize_symbol(t.get("symbol"))
        to = t.get("to")
        if frm not in states or to not in states:
            raise AutomataDefinitionError(
                f"Transisi ({frm}, {sym}, {to}) memuat state yang tidak terdaftar."
            )
        if sym != "ε" and sym not in alphabet:
            raise AutomataDefinitionError(
                f"Simbol transisi '{sym}' tidak terdapat pada alphabet."
            )
        key = (frm, sym)
        transition_table.setdefault(key, set()).add(to)

    # Validasi DFA: tidak boleh ada epsilon transition & tidak boleh multi-target
    if automata_type == "DFA":
        for (frm, sym), targets in transition_table.items():
            if sym == "ε":
                raise AutomataDefinitionError("DFA tidak boleh memiliki transisi epsilon.")
            if len(targets) > 1:
                raise AutomataDefinitionError(
                    f"DFA tidak boleh memiliki lebih dari satu tujuan untuk ({frm}, {sym})."
                )

    return {
        "states": states,
        "alphabet": alphabet,
        "transition_table": transition_table,
        "start_state": start_state,
        "final_states": set(final_states),
        "input_string": input_string,
        "type": automata_type,
    }


def epsilon_closure(transition_table, state_set):
    """Menghitung epsilon-closure dari sekumpulan state."""
    stack = list(state_set)
    closure = set(state_set)
    while stack:
        s = stack.pop()
        targets = transition_table.get((s, "ε"), set())
        for t in targets:
            if t not in closure:
                closure.add(t)
                stack.append(t)
    return closure


def simulate_dfa(automata):
    """Simulasi DFA, menghasilkan trace langkah demi langkah."""
    table = automata["transition_table"]
    current = automata["start_state"]
    trace = [{"step": 0, "state": current, "symbol": None, "note": "Start"}]

    for i, sym in enumerate(automata["input_string"]):
        key = (current, sym)
        if key not in table:
            trace.append({
                "step": i + 1, "state": None, "symbol": sym,
                "note": f"Tidak ada transisi dari '{current}' dengan simbol '{sym}' -> DITOLAK"
            })
            return {"accepted": False, "trace": trace, "final_state": None}
        current = next(iter(table[key]))
        trace.append({"step": i + 1, "state": current, "symbol": sym, "note": "Berpindah state"})

    accepted = current in automata["final_states"]
    trace.append({
        "step": len(automata["input_string"]) + 1,
        "state": current, "symbol": None,
        "note": "DITERIMA" if accepted else "DITOLAK (bukan final state)"
    })
    return {"accepted": accepted, "trace": trace, "final_state": current}


def simulate_nfa(automata):
    """
    Simulasi NFA dengan pendekatan subset construction on-the-fly.
    Trace berisi himpunan state aktif pada tiap langkah.
    """
    table = automata["transition_table"]
    current_set = epsilon_closure(table, {automata["start_state"]})
    trace = [{
        "step": 0, "state": sorted(current_set), "symbol": None,
        "note": "Start (dengan epsilon-closure)"
    }]

    for i, sym in enumerate(automata["input_string"]):
        next_set = set()
        for s in current_set:
            next_set |= table.get((s, sym), set())
        next_set = epsilon_closure(table, next_set)

        if not next_set:
            trace.append({
                "step": i + 1, "state": [], "symbol": sym,
                "note": f"Tidak ada transisi valid dengan simbol '{sym}' -> DITOLAK"
            })
            return {"accepted": False, "trace": trace, "final_state": []}

        current_set = next_set
        trace.append({
            "step": i + 1, "state": sorted(current_set), "symbol": sym,
            "note": "Berpindah ke himpunan state baru"
        })

    accepted = bool(current_set & automata["final_states"])
    trace.append({
        "step": len(automata["input_string"]) + 1,
        "state": sorted(current_set), "symbol": None,
        "note": "DITERIMA" if accepted else "DITOLAK (tidak ada final state pada himpunan aktif)"
    })
    return {"accepted": accepted, "trace": trace, "final_state": sorted(current_set)}


def run_automata(data):
    automata = parse_automata(data)
    if automata["type"] == "DFA":
        result = simulate_dfa(automata)
    else:
        result = simulate_nfa(automata)
    result["mermaid"] = build_mermaid_diagram(automata)
    result["type"] = automata["type"]
    return result


def build_mermaid_diagram(automata):
    """
    Membangun sintaks Mermaid.js (flowchart LR) untuk memvisualisasikan
    diagram state automata.
    """
    lines = ["flowchart LR"]
    # Node untuk start state (panah masuk dari titik virtual)
    lines.append('    START((" ")) -->|start| %s' % _mermaid_id(automata["start_state"]))

    for s in automata["states"]:
        node_id = _mermaid_id(s)
        label = s
        if s in automata["final_states"]:
            lines.append(f'    {node_id}(("{label}"))')
        else:
            lines.append(f'    {node_id}("{label}")')

    # Gabungkan transisi dengan (from,to) sama agar label rapi
    merged = {}
    for (frm, sym), targets in automata["transition_table"].items():
        for to in targets:
            key = (frm, to)
            merged.setdefault(key, []).append(sym)

    for (frm, to), symbols in merged.items():
        label = ",".join(symbols)
        lines.append(f'    {_mermaid_id(frm)} -->|"{label}"| {_mermaid_id(to)}')

    lines.append("    classDef final stroke:#00b894,stroke-width:3px;")
    for fs in automata["final_states"]:
        lines.append(f"    class {_mermaid_id(fs)} final;")

    return "\n".join(lines)


def _mermaid_id(state_name):
    """Mermaid node id tidak boleh memuat spasi/simbol aneh."""
    return "S_" + "".join(ch if ch.isalnum() else "_" for ch in str(state_name))
