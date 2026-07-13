# routes/fsa_routes.py
"""Route untuk modul Finite State Automata (DFA & NFA)."""
from flask import Blueprint, render_template, request, jsonify
from utils.fsa_utils import run_automata, AutomataDefinitionError

fsa_bp = Blueprint("fsa", __name__)


@fsa_bp.route("/fsa")
def fsa_page():
    return render_template("fsa.html")


@fsa_bp.route("/api/fsa/simulate", methods=["POST"])
def simulate():
    data = request.get_json(force=True)
    try:
        result = run_automata(data)
        return jsonify({"success": True, "result": result})
    except AutomataDefinitionError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": f"Terjadi kesalahan: {e}"}), 500
