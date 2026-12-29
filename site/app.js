const SERVER_URL = (window.SERVER_URL || "").replace(/\/+$/, "");
const form = document.getElementById("message-form");
const list = document.getElementById("messages");
const status = document.getElementById("form-status");
const note = document.getElementById("api-note");
const healthLink = document.getElementById("health-link");
const submitButton = document.getElementById("submit");

function escapeHtml(s) {
  const div = document.createElement("div");
  div.textContent = s;
  return div.innerHTML;
}

function formatTime(iso) {
  const d = new Date(iso);
  if (isNaN(d)) return "";
  return d.toLocaleString("ru-RU");
}

function renderMessages(messages) {
  if (!messages || messages.length === 0) {
    list.innerHTML = '<li class="empty">Пока нет записей — отправьте первое сообщение.</li>';
    return;
  }
  list.innerHTML = messages.map(m => `
    <li class="message">
      <div class="message-head">
        <strong>${escapeHtml(m.name)}</strong>
        <time>${escapeHtml(formatTime(m.created_at))}</time>
      </div>
      <p>${escapeHtml(m.text)}</p>
    </li>`).join("");
}

async function fetchMessages() {
  note.textContent = "";
  try {
    const res = await fetch(`${SERVER_URL}/api/messages?limit=20`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    renderMessages(data.messages || []);
    note.textContent = `Сервер отвечает: ${SERVER_URL}`;
    healthLink.textContent = `Сервер: ${SERVER_URL}`;
  } catch (err) {
    list.innerHTML = '<li class="empty">Не удалось подключиться к серверу.</li>';
    note.textContent = "Укажите реальный адрес сервера в config.js и откройте страницу заново.";
    healthLink.textContent = "Сервер: недоступен";
  }
}

async function submit(e) {
  e.preventDefault();
  const name = document.getElementById("name").value.trim();
  const text = document.getElementById("text").value.trim();
  status.textContent = "";
  if (!name || !text) {
    status.textContent = "Заполните имя и текст.";
    return;
  }
  submitButton.disabled = true;
  submitButton.textContent = "Отправка…";
  try {
    const res = await fetch(`${SERVER_URL}/api/messages`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, text })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
    status.textContent = "Сообщение сохранено на сервере.";
    form.reset();
    await fetchMessages();
  } catch (err) {
    status.textContent = `Ошибка: ${err.message}`;
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Отправить на сервер";
  }
}

form.addEventListener("submit", submit);
fetchMessages();
