# routes/pda_routes.py
"""Route untuk modul Pushdown Automata (PDA) dan CFG Parsing."""
from flask import Blueprint, render_template, request, jsonify
from utils.cfg_utils import (
    parse_grammar_text, identify_grammar_type, derive_string,
    simulate_pda_from_derivation, GrammarError
)

pda_bp = Blueprint("pda", __name__)


@pda_bp.route("/pda")
def pda_page():
    return render_template("pda.html")


@pda_bp.route("/api/pda/parse", methods=["POST"])
def parse():
    data = request.get_json(force=True)
    grammar_text = data.get("grammar", "")
    target = data.get("string", "")

    try:
        productions, start_symbol, nonterminals, terminals = parse_grammar_text(grammar_text)
        grammar_type = identify_grammar_type(productions)

        leftmost = derive_string(productions, start_symbol, target, mode="leftmost", nonterminals=nonterminals)
        rightmost = derive_string(productions, start_symbol, target, mode="rightmost", nonterminals=nonterminals)

        pda_trace = None
        if leftmost["success"]:
            pda_result = simulate_pda_from_derivation(productions, start_symbol, leftmost["steps"], target)
            pda_trace = pda_result["trace"]

        return jsonify({
            "success": True,
            "result": {
                "accepted": leftmost["success"],
                "grammar_type": grammar_type,
                "leftmost_steps": leftmost["steps"],
                "rightmost_steps": rightmost["steps"],
                "tree": leftmost["tree"],
                "pda_trace": pda_trace,
                "start_symbol": start_symbol,
            }
        })
    except GrammarError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": f"Terjadi kesalahan: {e}"}), 500
