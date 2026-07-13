// static/js/cnf.js
// Logika interaktif untuk halaman Hierarki Chomsky & konversi CNF.

const STEP_LABELS = [
  { key: "original", title: "Grammar Awal", desc: "Grammar CFG seperti yang dimasukkan pengguna." },
  { key: "new_start", title: "Langkah 1: Tambah Start Symbol Baru", desc: "Menambahkan simbol awal baru agar start symbol tidak muncul di ruas kanan manapun." },
  { key: "eliminate_epsilon", title: "Langkah 2: Eliminasi Epsilon Production", desc: "Menghapus produksi ε dan menyesuaikan produksi lain yang bergantung pada simbol nullable." },
  { key: "eliminate_unit", title: "Langkah 3: Eliminasi Unit Production", desc: "Menghapus produksi berbentuk A → B (unit production)." },
  { key: "eliminate_useless", title: "Langkah 4: Eliminasi Useless Symbol", desc: "Menghapus simbol yang tidak menghasilkan string terminal (non-generating) dan simbol yang tidak dapat dicapai (unreachable)." },
  { key: "after_terminal_substitution", title: "Langkah 5a: Substitusi Terminal", desc: "Mengganti terminal pada produksi panjang (>1 simbol) dengan non-terminal baru." },
  { key: "final_cnf", title: "Langkah 5b: Binarisasi (Bentuk Akhir CNF)", desc: "Memecah produksi dengan lebih dari 2 simbol menjadi rangkaian produksi biner A → BC." },
];

function highlightChomskyRing(type) {
  document.querySelectorAll(".chomsky-ring").forEach((r) => r.classList.remove("highlight"));
  const ring = document.querySelector(`.ring-${type}`);
  if (ring) ring.classList.add("highlight");
}

function renderSteps(steps) {
  const container = document.getElementById("cnfStepsContainer");
  container.innerHTML = "";

  STEP_LABELS.forEach((label, idx) => {
    const grammarLines = steps[label.key];
    if (!grammarLines) return;

    const card = document.createElement("div");
    card.className = "info-card cnf-step-card";
    card.innerHTML = `
      <div class="d-flex align-items-center gap-3 mb-3">
        <span class="cnf-step-number">${idx + 1}</span>
        <div>
          <h6 class="mb-0">${label.title}</h6>
          <p class="text-secondary small mb-0">${label.desc}</p>
        </div>
      </div>
      <pre class="doc-code mb-0">${grammarLines.join("\n") || "(tidak ada produksi)"}</pre>
    `;
    container.appendChild(card);
  });

  if (steps.nullable_symbols && steps.nullable_symbols.length) {
    appendInfoNote(`<strong>Simbol nullable:</strong> ${steps.nullable_symbols.join(", ")}`);
  }
  if (steps.removed_non_generating && steps.removed_non_generating.length) {
    appendInfoNote(`<strong>Simbol non-generating yang dihapus:</strong> ${steps.removed_non_generating.join(", ")}`);
  }
  if (steps.removed_unreachable && steps.removed_unreachable.length) {
    appendInfoNote(`<strong>Simbol unreachable yang dihapus:</strong> ${steps.removed_unreachable.join(", ")}`);
  }
}

function appendInfoNote(html) {
  const container = document.getElementById("cnfStepsContainer");
  const note = document.createElement("div");
  note.className = "alert alert-info small";
  note.innerHTML = html;
  container.appendChild(note);
}

async function runConvert() {
  hideError("cnfError");
  const grammar = document.getElementById("cnfGrammarInput").value;

  const btn = document.getElementById("convertBtn");
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Memproses...';

  try {
    const result = await postJSON("/api/cnf/convert", { grammar });

    document.getElementById("cnfPlaceholder").classList.add("d-none");
    document.getElementById("cnfResultContent").classList.remove("d-none");

    document.getElementById("cnfGrammarTypeText").innerHTML =
      `<strong>${result.grammar_type.name}</strong><br>${result.grammar_type.description}`;

    highlightChomskyRing(result.grammar_type.type);
    renderSteps(result.steps);
  } catch (err) {
    showError("cnfError", err.message);
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-arrow-repeat me-1"></i>Konversi ke CNF';
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("cnfGrammarInput").value = "S -> A B\nA -> a A | ε\nB -> b B | b";
  document.getElementById("convertBtn").addEventListener("click", runConvert);
});
