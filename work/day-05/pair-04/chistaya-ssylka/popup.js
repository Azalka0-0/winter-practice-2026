const el = (id) => document.getElementById(id);
const TRACKING = /^(utm_.+|fbclid|gclid|yclid|_openstat)$/i;

function transform(text) {
  return text.split(/\r?\n/).map((line) => line.trim()).filter(Boolean).map((line) => {
    // 1.0.1: у ссылки, вставленной из текста, убираем точку или запятую в конце
    line = line.replace(/[.,;]+$/, "");
    try {
      const url = new URL(line);
      if (!/^https?:$/.test(url.protocol)) return line;
      for (const key of [...url.searchParams.keys()]) {
        if (TRACKING.test(key)) url.searchParams.delete(key);
      }
      return url.href;
    } catch {
      return line; // это не ссылка, оставляем как есть
    }
  }).join("\n");
}

el("save").onclick = async () => {
  const input = el("input").value;
  const output = transform(input);
  if (!output) {
    el("output").value = "";
    el("status").textContent = "Вставьте ссылку";
    return;
  }
  el("output").value = output;
  await chrome.storage.local.set({ last: { input, output } });
  el("status").textContent = "Готово";
};

el("copy").onclick = async () => {
  if (!el("output").value) return;
  await navigator.clipboard.writeText(el("output").value);
  el("status").textContent = "Скопировано";
};

chrome.storage.local.get("last").then(({ last }) => {
  if (!last) return;
  el("input").value = last.input;
  el("output").value = last.output;
});
