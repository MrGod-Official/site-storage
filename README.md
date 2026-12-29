# Хранилище данных — сайт (GitHub Pages) + сервер (Render)

Статический лендинг на GitHub Pages отправляет сообщения в Flask-сервер на Render.
Сервер сохраняет их в SQLite (`DATABASE_PATH`, по умолчанию `server/data.db`).

## Структура

```
├── render.yaml            # blueprint для Render (из корня репозитория)
├── server/
│   ├── app.py             # Flask API: /api/health, GET/POST /api/messages
│   ├── requirements.txt
│   └── data.db            # создаётся при запуске, в git не попадает
└── docs/
    ├── index.html
    ├── style.css
    ├── app.js
    └── config.js          # адрес сервера Render
```

## Локальный запуск

```powershell
cd server
python -m pip install -r requirements.txt
python app.py                 # http://localhost:5000
```

Проверка API:

- `GET /api/health` → `{"status": "ok", ...}`
- `GET /api/messages?limit=20` → `{"messages": [...]}`
- `POST /api/messages` с JSON `{"name": "...", "text": "..."}` → `201`

Сайт можно открыть файлом `docs/index.html`, но для отправки нужно указать в
`docs/config.js` реальный адрес сервера (локально — `http://localhost:5000`).

## 1. Сайт на GitHub Pages

1. Создайте публичный репозиторий и загрузите проект (ветка `main`).
2. Settings → Pages → Source: **Deploy from a branch** → `main`, папка **`/docs`** → Save.
3. Через минуту сайт будет доступен: `https://<логин>.github.io/<репозиторий>/`.

## 2. Сервер на Render

1. На render.com: **New → Blueprint** и выберите репозиторий — Render прочитает
   `render.yaml` (`rootDir: server`, старт `gunicorn app:app`, health check `/api/health`).
2. Либо вручную **New → Web Service**: root directory `server`,
   build `pip install -r requirements.txt`,
   start `gunicorn app:app --bind 0.0.0.0:$PORT`.
3. URL сервиса прописан в `docs/config.js` (`https://site-storage-server.onrender.com`). При смене имени сервиса обновите `docs/config.js`
   (`window.SERVER_URL = "https://..."`) и закоммитьте — сайт начнёт обращаться к серверу.

## Важно про бесплатный тариф Render

- Файловая система эфемерная: после перезапуска/сна сервиса `data.db` сбрасывается
  к начальному состоянию. Для постоянного хранения подключите Render Postgres
  (переменная окружения с строкой подключения) или платный persistent disk.
- Бесплатный сервис засыпает через ~15 минут без запросов; первый запрос после сна
  занимает до ~1 минуты.
