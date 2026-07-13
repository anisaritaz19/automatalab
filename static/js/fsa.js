// static/js/fsa.js
// Logika interaktif untuk halaman simulator DFA/NFA.

let transitionRowCount = 0;

function createTransitionRow(from = "", symbol = "", to = "") {
  transitionRowCount += 1;
  const rowId = `trow-${transitionRowCount}`;
  const wrapper = document.createElement("div");
  wrapper.className = "transition-row";
  wrapper.id = rowId;
  wrapper.innerHTML = `
    <input type="text" class="form-control form-control-dark t-from" placeholder="from" value="${from}">
    <input type="text" class="form-control form-control-dark t-symbol" placeholder="symbol" value="${symbol}">
    <input type="text" class="form-control form-control-dark t-to" placeholder="to" value="${to}">
    <button type="button" class="btn-remove-row" title="Hapus"><i class="bi bi-trash3"></i></button>
  `;
  wrapper.querySelector(".btn-remove-row").addEventListener("click", () => wrapper.remove());
  document.getElementById("transitionsList").appendChild(wrapper);
}

function getTransitions() {
  const rows = document.querySelectorAll("#transitionsList .transition-row");
  const transitions = [];
  rows.forEach((row) => {
    const from = row.querySelector(".t-from").value.trim();
    const symbol = row.querySelector(".t-symbol").value.trim();
    const to = row.querySelector(".t-to").value.trim();
    if (from && to) {
      transitions.push({ from, symbol, to });
    }
  });
  return transitions;
}

function refreshStateSelectors() {
  const states = parseCommaList(document.getElementById("statesInput").value);
  const startSelect = document.getElementById("startStateSelect");
  const finalSelect = document.getElementById("finalStatesSelect");

  const prevStart = startSelect.value;
  const prevFinals = Array.from(finalSelect.selectedOptions).map((o) => o.value);

  startSelect.innerHTML = "";
  finalSelect.innerHTML = "";

  states.forEach((s) => {
    const opt1 = document.createElement("option");
    opt1.value = s; opt1.textContent = s;
    startSelect.appendChild(opt1);

    const opt2 = document.createElement("option");
    opt2.value = s; opt2.textContent = s;
    finalSelect.appendChild(opt2);
  });

  if (states.includes(prevStart)) startSelect.value = prevStart;
  Array.from(finalSelect.options).forEach((o) => {
    if (prevFinals.includes(o.value)) o.selected = true;
  });

  finalSelect.size = Math.max(2, Math.min(states.length, 5));
}

function renderTrace(trace) {
  const tbody = document.getElementById("traceTableBody");
  tbody.innerHTML = "";
  trace.forEach((row) => {
    const stateDisplay = Array.isArray(row.state) ? `{ ${row.state.join(", ")} }` : (row.state ?? "-");
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${row.step}</td>
      <td>${row.symbol ?? "-"}</td>
      <td><code>${stateDisplay}</code></td>
      <td class="text-secondary">${row.note}</td>
    `;
    tbody.appendChild(tr);
  });
}

async function runSimulation() {
  hideError("fsaError");
  const type = document.getElementById("typeNFA").checked ? "NFA" : "DFA";
  const states = parseCommaList(document.getElementById("statesInput").value);
  const alphabet = parseCommaList(document.getElementById("alphabetInput").value);
  const transitions = getTransitions();
  const start_state = document.getElementById("startStateSelect").value;
  const final_states = Array.from(document.getElementById("finalStatesSelect").selectedOptions).map((o) => o.value);
  const input_string = document.getElementById("inputStringField").value.trim();

  const payload = { type, states, alphabet, transitions, start_state, final_states, input_string };

  const btn = document.getElementById("simulateBtn");
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Memproses...';

  try {
    const result = await postJSON("/api/fsa/simulate", payload);

    document.getElementById("fsaResultPlaceholder").classList.add("d-none");
    document.getElementById("fsaResultContent").classList.remove("d-none");

    const badge = document.getElementById("resultBadge");
    if (result.accepted) {
      badge.textContent = "DITERIMA";
      badge.className = "status-badge accepted";
    } else {
      badge.textContent = "DITOLAK";
      badge.className = "status-badge rejected";
    }

    renderTrace(result.trace);
    await renderMermaid("mermaidContainer", result.mermaid);
  } catch (err) {
    showError("fsaError", err.message);
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-play-fill me-1"></i>Jalankan Simulasi';
  }
}

document.addEventListener("DOMContentLoaded", () => {
  // Baris transisi contoh default
  createTransitionRow("q0", "a", "q1");
  createTransitionRow("q1", "b", "q2");
  createTransitionRow("q1", "a", "q1");
  createTransitionRow("q2", "a", "q1");
  createTransitionRow("q2", "b", "q2");

  refreshStateSelectors();
  document.getElementById("startStateSelect").value = "q0";
  Array.from(document.getElementById("finalStatesSelect").options).forEach((o) => {
    if (o.value === "q2") o.selected = true;
  });
  document.getElementById("inputStringField").value = "aab";

  document.getElementById("statesInput").addEventListener("input", refreshStateSelectors);
  document.getElementById("addTransitionBtn").addEventListener("click", () => createTransitionRow());
  document.getElementById("simulateBtn").addEventListener("click", runSimulation);
});
