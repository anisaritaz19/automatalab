// static/js/pda.js
// Logika interaktif untuk halaman Pushdown Automata & CFG Parsing.

function renderDerivationSteps(elementId, steps) {
  const el = document.getElementById(elementId);
  if (!steps || steps.length === 0) {
    el.textContent = "Tidak ditemukan derivasi yang menghasilkan string tersebut.";
    return;
  }
  el.textContent = steps.map((s, i) => `${i === 0 ? "  " : "⇒ "}${s}`).join("\n");
}

function buildTreeNode(node) {
  const wrap = document.createElement("div");
  wrap.className = "tree-node-wrap";

  const label = document.createElement("div");
  const isTerminal = !node.children || node.children.length === 0 || (node.children.length === 1 && node.children[0].symbol === "ε");
  label.className = "tree-node" + (isTerminal ? " terminal" : "");
  label.textContent = node.symbol;
  wrap.appendChild(label);

  if (node.children && node.children.length > 0) {
    const childrenWrap = document.createElement("div");
    childrenWrap.className = "tree-children";
    node.children.forEach((child) => {
      childrenWrap.appendChild(buildTreeNode(child));
    });
    wrap.appendChild(childrenWrap);
  }
  return wrap;
}

function renderTree(tree) {
  const container = document.getElementById("treeContainer");
  container.innerHTML = "";
  if (!tree) {
    container.innerHTML = '<p class="text-secondary">Parse tree tidak tersedia karena string tidak dapat diturunkan dari grammar.</p>';
    return;
  }
  container.appendChild(buildTreeNode(tree));
}

function renderStackTrace(trace) {
  const tbody = document.getElementById("stackTableBody");
  tbody.innerHTML = "";
  if (!trace) {
    tbody.innerHTML = '<tr><td colspan="3" class="text-secondary">Simulasi stack tidak tersedia.</td></tr>';
    return;
  }
  trace.forEach((row) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><code>[ ${row.stack.join(" ")} ]</code></td>
      <td><code>${row.input_remaining || "ε"}</code></td>
      <td class="text-secondary">${row.action}</td>
    `;
    tbody.appendChild(tr);
  });
}

function setupTabs() {
  const buttons = document.querySelectorAll("#pdaTabs .nav-link");
  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      buttons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      document.querySelectorAll(".pda-tab-pane").forEach((p) => p.classList.add("d-none"));
      document.getElementById(`tab-${btn.dataset.tab}`).classList.remove("d-none");
    });
  });
}

async function runParse() {
  hideError("pdaError");
  const grammar = document.getElementById("grammarInput").value;
  const targetString = document.getElementById("targetStringInput").value.trim();

  const btn = document.getElementById("parseBtn");
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Memproses...';

  try {
    const result = await postJSON("/api/pda/parse", { grammar, string: targetString });

    document.getElementById("pdaPlaceholder").classList.add("d-none");
    document.getElementById("pdaResultContent").classList.remove("d-none");

    const badge = document.getElementById("pdaStatusBadge");
    if (result.accepted) {
      badge.textContent = "STRING DITERIMA";
      badge.className = "status-badge accepted";
    } else {
      badge.textContent = "STRING DITOLAK";
      badge.className = "status-badge rejected";
    }

    document.getElementById("grammarTypeText").innerHTML =
      `<strong>${result.grammar_type.name}</strong><br>${result.grammar_type.description}`;

    renderDerivationSteps("leftmostOutput", result.leftmost_steps);
    renderDerivationSteps("rightmostOutput", result.rightmost_steps);
    renderTree(result.tree);
    renderStackTrace(result.pda_trace);
  } catch (err) {
    showError("pdaError", err.message);
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-play-fill me-1"></i>Parsing Grammar';
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("grammarInput").value = "S -> a S b | ε";
  document.getElementById("targetStringInput").value = "aabb";
  setupTabs();
  document.getElementById("parseBtn").addEventListener("click", runParse);
});
