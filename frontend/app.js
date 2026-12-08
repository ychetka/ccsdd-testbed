const $ = (sel) => document.querySelector(sel);

async function checkHealth() {
  try {
    const r = await fetch("/api/health");
    const j = await r.json();
    $("#health").textContent = j.status === "ok" ? "api: ok" : "api: ?";
    $("#health").className = "badge ok";
  } catch {
    $("#health").textContent = "api: down";
    $("#health").className = "badge err";
  }
}

function render(data) {
  const files = data.files || [];
  const t = data.totals || {
    files: files.length,
    bytes: files.reduce((s, f) => s + f.bytes, 0),
    lines: files.reduce((s, f) => s + f.lines, 0),
    words: files.reduce((s, f) => s + f.words, 0),
    links: files.reduce((s, f) => s + f.links, 0),
    code_blocks: files.reduce((s, f) => s + f.code_blocks, 0),
    headers: files.reduce(
      (acc, f) => {
        for (const k in f.headers) acc[k] = (acc[k] || 0) + f.headers[k];
        return acc;
      },
      {}
    ),
  };

  $("#totals").innerHTML = [
    ["files", t.files], ["bytes", t.bytes], ["lines", t.lines],
    ["words", t.words], ["links", t.links], ["code blocks", t.code_blocks],
    ["headers", Object.values(t.headers).reduce((a, b) => a + b, 0)],
  ].map(([k, v]) => `<div class="card"><b>${v}</b><span>${k}</span></div>`).join("");

  const maxBytes = Math.max(1, ...files.map((f) => f.bytes));
  $("#chart").innerHTML = files
    .map(
      (f) => `<div class="bar-row">
        <span class="bar-label" title="${f.path}">${f.path}</span>
        <div class="bar" style="width:${(f.bytes / maxBytes) * 100}%">${f.bytes}</div>
      </div>`
    )
    .join("");

  $("#files tbody").innerHTML = files
    .map((f) => {
      const h4 = (f.headers.h4 || 0) + (f.headers.h5 || 0) + (f.headers.h6 || 0);
      return `<tr>
        <td title="${f.path}">${f.path}</td><td>${f.bytes}</td><td>${f.lines}</td>
        <td>${f.words}</td><td>${f.headers.h1}</td><td>${f.headers.h2}</td>
        <td>${f.headers.h3}</td><td>${h4}</td><td>${f.links}</td><td>${f.code_blocks}</td>
      </tr>`;
    })
    .join("");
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
