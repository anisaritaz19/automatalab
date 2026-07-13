// static/js/regex.js
// Logika interaktif untuk halaman Regular Expression.

function renderMatchTable(testResults) {
  const tbody = document.getElementById("matchTableBody");
  tbody.innerHTML = "";
  testResults.forEach((row) => {
    const tr = document.createElement("tr");
    const statusHtml = row.matched
      ? '<span class="status-badge accepted">COCOK</span>'
      : '<span class="status-badge rejected">TIDAK COCOK</span>';
    tr.innerHTML = `<td><code>${row.string || "(empty)"}</code></td><td>${statusHtml}</td>`;
    tbody.appendChild(tr);
  });
}

function renderGrammar(grammar) {
  document.getElementById("startSymbolLabel").textContent = grammar.start_symbol;
  document.getElementById("grammarOutput").textContent = grammar.productions.join("\n");
}

async function runRegexTest() {
  hideError("regexError");
  const pattern = document.getElementById("patternInput").value.trim();
  const strings = document.getElementById("stringsInput").value
    .split("\n")
    .map((s) => s.trim())
    .filter((s) => s.length >= 0 && s !== undefined)
    .filter((s, idx, arr) => !(s === "" && idx === arr.length - 1)); // buang baris kosong terakhir

  const btn = document.getElementById("testRegexBtn");
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Memproses...';

  try {
    const result = await postJSON("/api/regex/test", { pattern, strings });

    document.getElementById("regexPlaceholder").classList.add("d-none");
    document.getElementById("regexResultContent").classList.remove("d-none");

    renderMatchTable(result.test_results);
    renderGrammar(result.grammar);
    await renderMermaid("mermaidContainer", result.mermaid);
  } catch (err) {
    showError("regexError", err.message);
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-play-fill me-1"></i>Proses Regex';
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("patternInput").value = "(a|b)*abb";
  document.getElementById("stringsInput").value = "aabb\nabb\naaab\nbabb";
  document.getElementById("testRegexBtn").addEventListener("click", runRegexTest);
});
