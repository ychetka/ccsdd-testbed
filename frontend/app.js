const $ = (sel) => document.querySelector(sel);

function el(tag, text, className) {
  const n = document.createElement(tag);
  if (className) n.className = className;
  if (text !== undefined && text !== null) n.textContent = text;
  return n;
}

async function checkHealth() {
  const badge = $("#health");
  try {
    const r = await fetch("/api/health");
    const j = await r.json();
    badge.textContent = j.status === "ok" ? "api: ok" : "api: ?";
    badge.className = "badge " + (j.status === "ok" ? "ok" : "");
  } catch {
    badge.textContent = "api: down";
    badge.className = "badge err";
  }
}

function computeTotals(files) {
  const headers = {};
  const t = {
    files: files.length, bytes: 0, lines: 0, words: 0,
    links: 0, code_blocks: 0, headers,
  };
  for (const f of files) {
    t.bytes += f.bytes; t.lines += f.lines; t.words += f.words;
    t.links += f.links; t.code_blocks += f.code_blocks;
    for (const k in f.headers) headers[k] = (headers[k] || 0) + f.headers[k];
  }
  return t;
}

function render(data) {
  const files = data.files || [];
  const t = data.totals || computeTotals(files);
  const headerTotal = Object.values(t.headers).reduce((a, b) => a + b, 0);

  const totals = $("#totals");
  totals.replaceChildren();
  for (const [k, v] of [
    ["files", t.files], ["bytes", t.bytes], ["lines", t.lines],
    ["words", t.words], ["links", t.links],
    ["code blocks", t.code_blocks], ["headers", headerTotal],
  ]) {
    const card = el("div", null, "card");
    card.append(el("b", v), el("span", k));
    totals.append(card);
  }

  const chart = $("#chart");
  chart.replaceChildren();
  const maxBytes = Math.max(1, ...files.map((f) => f.bytes));
  for (const f of files) {
    const row = el("div", null, "bar-row");
    const label = el("span", f.path, "bar-label");
    label.title = f.path;
    const bar = el("div", f.bytes, "bar");
    bar.style.width = `${(f.bytes / maxBytes) * 100}%`;
    row.append(label, bar);
    chart.append(row);
  }

  const tbody = $("#files tbody");
  tbody.replaceChildren();
  for (const f of files) {
    const h4 = (f.headers.h4 || 0) + (f.headers.h5 || 0) + (f.headers.h6 || 0);
    const tr = document.createElement("tr");
    const path = el("td", f.path);
    path.title = f.path;
    tr.append(
      path, el("td", f.bytes), el("td", f.lines), el("td", f.words),
      el("td", f.headers.h1), el("td", f.headers.h2), el("td", f.headers.h3),
      el("td", h4), el("td", f.links), el("td", f.code_blocks),
    );
    tbody.append(tr);
  }
}

async function analyze() {
  const path = $("#path").value.trim() || ".";
  const r = await fetch(`/api/stats?path=${encodeURIComponent(path)}`);
  const j = await r.json();
  if (!r.ok) return alert(j.error || "error");
  render(j);
}

async function upload(ev) {
  const file = ev.target.files[0];
  if (!file) return;
  const fd = new FormData();
  fd.append("file", file);
  const r = await fetch("/api/stats", { method: "POST", body: fd });
  const j = await r.json();
  if (!r.ok) return alert(j.error || "error");
  render(j);
}

$("#analyze").addEventListener("click", analyze);
$("#path").addEventListener("keydown", (e) => e.key === "Enter" && analyze());
$("#file").addEventListener("change", upload);
checkHealth();
analyze();
