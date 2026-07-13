// static/js/common.js
// Fungsi utilitas bersama yang digunakan di berbagai halaman modul.

/** Parsing input "a, b, c" menjadi array ["a","b","c"], membuang entri kosong. */
function parseCommaList(value) {
  return value
    .split(",")
    .map((s) => s.trim())
    .filter((s) => s.length > 0);
}

/** Menampilkan pesan error pada elemen alert tertentu. */
function showError(elementId, message) {
  const el = document.getElementById(elementId);
  if (!el) return;
  el.textContent = message;
  el.classList.remove("d-none");
}

function hideError(elementId) {
  const el = document.getElementById(elementId);
  if (!el) return;
  el.classList.add("d-none");
}

/** Wrapper fetch POST JSON dengan penanganan error dasar. */
async function postJSON(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok || !data.success) {
    throw new Error(data.error || "Terjadi kesalahan pada server.");
  }
  return data.result;
}
