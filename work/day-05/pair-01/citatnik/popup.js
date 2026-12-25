const el = (id) => document.getElementById(id);

el("save").onclick = () => {
  const text = el("quote").value.trim();
  if (!text) {
    el("status").textContent = "Введите цитату";
    return;
  }
  const card = document.createElement("article");
  card.textContent = text;
  el("list").prepend(card);
  el("count").textContent = el("list").children.length;
  el("quote").value = "";
  el("status").textContent = "Сохранено до закрытия окна";
};
