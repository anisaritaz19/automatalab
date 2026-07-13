# routes/cnf_routes.py
"""Route untuk modul Hierarki Chomsky dan konversi CNF."""
from flask import Blueprint, render_template, request, jsonify
from utils.cfg_utils import parse_grammar_text, identify_grammar_type, GrammarError
from utils.cnf_utils import convert_to_cnf

cnf_bp = Blueprint("cnf", __name__)


@cnf_bp.route("/cnf")
def cnf_page():
    return render_template("cnf.html")


@cnf_bp.route("/api/cnf/convert", methods=["POST"])
def convert():
    data = request.get_json(force=True)
    grammar_text = data.get("grammar", "")

    try:
        productions, start_symbol, nonterminals, terminals = parse_grammar_text(grammar_text)
        grammar_type = identify_grammar_type(productions)
        cnf_result = convert_to_cnf(productions, start_symbol)

        return jsonify({
            "success": True,
            "result": {
                "grammar_type": grammar_type,
                "steps": cnf_result["steps"],
            }
        })
    except GrammarError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": f"Terjadi kesalahan: {e}"}), 500
