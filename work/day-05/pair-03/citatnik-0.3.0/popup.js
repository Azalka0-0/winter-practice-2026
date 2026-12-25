const el = (id) => document.getElementById(id);
const status = (message) => { el("status").textContent = message; };

async function read() {
  const data = await chrome.storage.local.get({ notes: [] });
  return data.notes;
}

async function change(notes, message) {
  await chrome.storage.local.set({ notes });
  await render();
  status(message);
}

function button(label, action) {
  const b = document.createElement("button");
  b.textContent = label;
  b.onclick = () => action().catch(fail);
  return b;
}

function fail(error) {
  console.error(error);
  status("Ошибка: " + error.message);
}

async function render() {
  const notes = await read();
  el("count").textContent = notes.length;
  el("list").replaceChildren(...notes.map((note) => {
    const card = document.createElement("article");
    const text = document.createElement("p");
    const source = document.createElement("small");
    text.textContent = note.text;
    source.textContent = note.source;
    card.append(text, source, button("Удалить", async () => {
      const current = await read();
      await change(current.filter((n) => n.id !== note.id), "Удалено");
    }));
    return card;
  }));
}

el("save").onclick = async () => {
  try {
    const text = el("quote").value.trim();
    if (!text) return status("Введите цитату");
    const source = el("source").value.trim() || "Без источника";
    const notes = await read();
    const note = { id: crypto.randomUUID(), text, source };
    await change([note, ...notes], "Сохранено");
    el("quote").value = "";
  } catch (error) {
    fail(error);
  }
};

el("take").onclick = async () => {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const [{ result }] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => ({ text: window.getSelection().toString().trim(), title: document.title })
    });
    if (!result.text) return status("Сначала выделите текст на странице");
    if (result.text.length > 400) return status("Выделено больше 400 знаков");
    el("quote").value = result.text;
    el("source").value = result.title.trim().slice(0, 100);
    status("Проверьте и нажмите «Сохранить»");
  } catch (error) {
    console.error(error);
    status("На этой странице взять текст нельзя. Введите вручную.");
  }
};

render().catch(fail);
