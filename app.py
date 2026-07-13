# app.py
"""
Capstone Project - Teori Bahasa dan Otomata
Aplikasi web interaktif untuk simulasi & visualisasi:
1. Finite State Automata (DFA/NFA)
2. Regular Expression
3. Pushdown Automata & CFG Parsing
4. Hierarki Chomsky & Chomsky Normal Form

Jalankan dengan: python app.py
Lalu buka http://127.0.0.1:5000 di browser.
"""
from flask import Flask

from routes.main_routes import main_bp
from routes.fsa_routes import fsa_bp
from routes.regex_routes import regex_bp
from routes.pda_routes import pda_bp
from routes.cnf_routes import cnf_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "capstone-teori-bahasa-otomata-2026"
    app.config["JSON_SORT_KEYS"] = False

    app.register_blueprint(main_bp)
    app.register_blueprint(fsa_bp)
    app.register_blueprint(regex_bp)
    app.register_blueprint(pda_bp)
    app.register_blueprint(cnf_bp)

    # Injeksi variabel global untuk navigasi aktif di semua template
    @app.context_processor
    def inject_globals():
        return {"app_name": "AutomataLab"}

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=5000)
