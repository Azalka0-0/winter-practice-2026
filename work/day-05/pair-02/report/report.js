const el = (id) => document.getElementById(id);
const DEMO = "date,minutes\n2026-12-14,25\n2026-12-14,15\n2026-12-15,30\n2026-12-16,45\n2026-12-16,25\n2026-12-17,20\n2026-12-18,25\n";

function group(text) {
  const [header, ...rows] = text.replace(/^\uFEFF/, "").trim().split(/\r?\n/);
  if (header !== "date,minutes") throw new Error("Нужен заголовок date,minutes");
  const days = new Map();
  let skipped = 0;
  for (const row of rows) {
    const match = row.match(/^(\d{4}-\d{2}-\d{2}),(\d+(?:\.\d+)?)$/);
    const date = match && new Date(match[1] + "T00:00:00Z");
    const valid = match && !Number.isNaN(date.getTime()) &&
      date.toISOString().slice(0, 10) === match[1];
    const minutes = match ? Number(match[2]) : 0;
    if (!valid || minutes < 1 || minutes > 90) {
      skipped++;
      continue;
    }
    days.set(match[1], (days.get(match[1]) || 0) + minutes);
  }
  return { days, skipped };
}

function show(text) {
  el("chart").replaceChildren();
  try {
    const { days, skipped } = group(text);
    const entries = [...days].sort();
    const total = entries.reduce((sum, [, m]) => sum + m, 0);
    const peak = Math.max(0, ...days.values());
    el("summary").textContent =
      `Всего: ${total} мин. Пик: ${peak} мин. Пропущено строк: ${skipped}`;
    for (const [day, minutes] of entries) {
      const row = document.createElement("div");
      row.className = "row";
      const label = document.createElement("span");
      const track = document.createElement("div");
      const bar = document.createElement("div");
      const value = document.createElement("span");
      label.textContent = day;
      bar.className = "bar";
      bar.style.width = (minutes / peak) * 100 + "%";
      value.textContent = minutes + " мин";
      track.append(bar);
      row.append(label, track, value);
      el("chart").append(row);
    }
  } catch (error) {
    el("summary").textContent = error.message;
  }
}

el("demo").onclick = () => show(DEMO);
el("file").onchange = async () => {
  const file = el("file").files[0];
  if (file) show(await file.text());
};
