# routes/regex_routes.py
"""Route untuk modul Regular Expression."""
from flask import Blueprint, render_template, request, jsonify
from utils.regex_utils import (
    match_string, regex_to_nfa, nfa_to_mermaid,
    nfa_to_right_linear_grammar, RegexError
)

regex_bp = Blueprint("regex", __name__)


@regex_bp.route("/regex")
def regex_page():
    return render_template("regex.html")


@regex_bp.route("/api/regex/test", methods=["POST"])
def test_regex():
    data = request.get_json(force=True)
    pattern = data.get("pattern", "").strip()
    strings = data.get("strings", [])

    if not pattern:
        return jsonify({"success": False, "error": "Pattern regex tidak boleh kosong."}), 400

    try:
        test_results = []
        for s in strings:
            matched = match_string(pattern, s)
            test_results.append({"string": s, "matched": matched})

        # Konversi regex -> NFA -> grammar reguler ekuivalen
        start, accept, all_states, alphabet = regex_to_nfa(pattern)
        grammar = nfa_to_right_linear_grammar(start, accept, all_states)
        mermaid = nfa_to_mermaid(start, accept, all_states)

        return jsonify({
            "success": True,
            "result": {
                "pattern": pattern,
                "test_results": test_results,
                "grammar": grammar,
                "mermaid": mermaid,
                "alphabet": alphabet,
                "state_count": len(all_states),
            }
        })
    except RegexError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": f"Terjadi kesalahan: {e}"}), 500
