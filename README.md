# AutomataLab — Capstone Project Teori Bahasa dan Otomata

Aplikasi web interaktif untuk simulasi dan visualisasi konsep Teori Bahasa dan
Otomata: Finite State Automata (DFA/NFA), Regular Expression, Pushdown
Automata & Context-Free Grammar, serta Hierarki Chomsky & Chomsky Normal Form.

## Fitur

1. **Finite State Automata** — simulator DFA & NFA, trace perpindahan state, visualisasi diagram (Mermaid.js).
2. **Regular Expression** — uji kecocokan string, grammar reguler ekuivalen, konversi regex ke NFA (Thompson's Construction).
3. **Pushdown Automata & CFG** — parsing CFG, leftmost & rightmost derivation, parse tree, simulasi stack PDA.
4. **Hierarki Chomsky & CNF** — identifikasi tipe grammar, konversi CFG ke Chomsky Normal Form bertahap.

Dilengkapi halaman **Home**, **About**, **Documentation**, dan **Contact**.

## Struktur Proyek

```
capstone/
├── app.py                  # Entry point Flask
├── requirements.txt
├── routes/                 # Blueprint per modul
│   ├── main_routes.py
│   ├── fsa_routes.py
│   ├── regex_routes.py
│   ├── pda_routes.py
│   └── cnf_routes.py
├── models/                 # Struktur data hasil pemrosesan
│   ├── fsa_model.py
│   ├── regex_model.py
│   ├── cfg_model.py
│   └── cnf_model.py
├── utils/                  # Logika inti algoritma
│   ├── fsa_utils.py
│   ├── regex_utils.py
│   ├── cfg_utils.py
│   └── cnf_utils.py
├── templates/              # Halaman HTML (Jinja2)
│   ├── base.html, home.html, about.html, documentation.html, contact.html
│   └── fsa.html, regex.html, pda.html, cnf.html
└── static/
    ├── css/style.css
    └── js/ (common.js, fsa.js, regex.js, pda.js, cnf.js)
```

## Instalasi & Menjalankan

```bash
# 1. Buat virtual environment (opsional tapi disarankan)
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependensi
pip install -r requirements.txt

# 3. Jalankan aplikasi
python app.py
```

Buka browser ke **http://127.0.0.1:5000**.

## Catatan Teknis

- Parser CFG pada modul 3 menggunakan pendekatan backtracking dengan batas
  kedalaman, sehingga paling optimal untuk grammar sederhana seperti pada
  contoh perkuliahan.
- Modul Regex mendukung operator dasar: `|`, `*`, `+`, `?`, dan pengelompokan `()`.
- Semua visualisasi diagram state menggunakan Mermaid.js yang dirender di sisi klien.
