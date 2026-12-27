# Помічник диспетчера (стартовий проєкт)

Усе, крім AI, уже працює: вхід, ролі, API, чат, база, договори, Redis, фоновий обробник, Docker.
Поки модель не підключена, чат відповідає «Модель ще не підключена».

AI-код додається блоками: знайдіть рядок `# ВСТАВИТИ N.N.N` і вставте блок замість нього.
Після вставки виконайте `docker compose restart app worker mcp`.

## Запуск на Mac

Ollama працює поза Docker, інакше вона не бачить GPU.

```bash
brew install ollama
ollama serve                          # в окремому терміналі
ollama pull qwen3.5:4b
ollama pull qwen3-embedding:0.6b
docker compose up -d --build
```

Чат: http://localhost:8000. Пароль усіх користувачів: `demo`.

| Логін | Що бачить |
|---|---|
| `dispatcher`, `admin` | усе |
| `manager` | лише клієнта Приклад-Маркет |
| `driver`, `driver2` | лише свої рейси, без цін і штрафів |

Головне питання: «Рейс UA-1042 запізнюється на 3 години. Що сказати клієнту і чи буде штраф?»

Ollama у Docker (Linux із GPU):

```bash
OLLAMA_URL=http://ollama:11434 docker compose --profile ollama up -d --build
docker compose exec ollama ollama pull qwen3.5:4b
docker compose exec ollama ollama pull qwen3-embedding:0.6b
```

## Корисні команди

```bash
docker compose exec app python -m pytest -q          # тести без моделі
docker compose restart app worker mcp                # після зміни коду
docker compose logs -f app worker mcp
docker compose down -v                               # скинути базу до початкових даних
```

## Будова

| Сервіс | Що робить |
|---|---|
| `app` | API, сторінка чату, порядок кроків (`app/chat.py`) |
| `worker` | фонова індексація договорів із черги Redis |
| `mcp` | MCP-сервер з інструментами про рейси |
| `db` | PostgreSQL з pgvector |
| `redis` | сесії, черга, кеш, пропозиції дій |

Порядок кроків задає код. Модель лише розуміє питання та формулює відповідь.
Штраф рахує код (`app/penalty.py`), права перевіряє код (`app/access.py` та блоки 6.x).

Усі компанії, договори, люди та телефони вигадані. Це навчальний проєкт: паролі `demo`
та `MCP_SECRET` за замовчуванням не годяться для справжнього сервера.

## Місця для блоків

| Блок | Що робить | Файл |
|---|---|---|
| 1.6.1 | виклик моделі | `app/ai/model.py` |
| 1.6.2 | налаштування моделі | `app/ai/model.py` |
| 1.6.3 | метрики | `app/ai/model.py` |
| 2.3.1 | тайм-аут і зрозуміла помилка | `app/ai/reliable.py` |
| 2.3.2 | повтор | `app/ai/reliable.py` |
| 2.3.3 | зупинка генерації | `app/ai/reliable.py` |
| 2.4.1 | останні повідомлення в межах бюджету | `app/ai/history.py` |
| 2.4.2 | підсумок старих повідомлень | `app/ai/history.py` |
| 3.4.1 | системний промпт з файлу | `app/ai/prompt.py` |
| 3.4.2 | складаємо запит | `app/ai/prompt.py` |
| 3.4.3 | розуміємо питання | `app/ai/prompt.py` |
| 4.6.1 | ділимо договір за пунктами | `app/ai/documents.py` |
| 4.6.2 | ембедінги | `app/ai/documents.py` |
| 4.6.3 | заміна версії без дублів | `app/ai/documents.py` |
| 4.7.1 | пошук у договорах | `app/ai/search.py` |
| 4.7.2 | пункти в запит і джерело | `app/ai/search.py` |
| 4.7.3 | чесне «не знайдено» | `app/ai/search.py` |
| 5.3.1 | інструменти get_shipment і find_delays | `app/ai/mcp_server.py` |
| 5.3.2 | код обирає інструмент | `app/ai/tools.py` |
| 5.4.1 | пропозиція перенести доставку | `app/ai/actions.py` |
| 5.4.2 | виконання після підтвердження, один раз | `app/ai/actions.py` |
| 6.3.1 | передаємо користувача в MCP | `app/ai/identity.py` |
| 6.3.2 | перевіряємо користувача в MCP | `app/ai/identity.py` |
| 6.4.1 | фільтр договорів до пошуку | `app/ai/roles.py` |
| 6.4.2 | водій без цін і штрафів | `app/ai/roles.py` |
| 7.4.1 | перевірка входу | `app/ai/filters.py` |
| 7.4.2 | перевірка відповіді | `app/ai/filters.py` |
| 7.4.3 | маскуємо телефони | `app/ai/filters.py` |
| 7.5.1 | безпечна відповідь | `app/ai/safety.py` |
| 7.5.2 | зберігаємо подію | `app/ai/safety.py` |
| 8.4.1 | ключ кешу | `app/ai/cache.py` |
| 8.4.2 | читання і запис у Redis | `app/ai/cache.py` |
| 8.5.1 | прості питання без моделі | `app/ai/routing.py` |
| 8.5.2 | картка рейсу, якщо модель не працює | `app/ai/routing.py` |
| 8.6.1 | ліміт паралельних запитів | `app/ai/load.py` |
| 9.4.1 | кожен крок зі спільним request_id | `app/ai/logs.py` |
| 9.4.2 | денний звіт на SQL | `app/ai/logs.py` |
| 9.5.1 | контрольні питання | `app/ai/quality.py` |
| 9.5.2 | модель як суддя формулювання | `app/ai/quality.py` |
| 9.6.1 | що зламалось, за request_id | `app/ai/release.py` |
| 9.6.2 | відкат промпту одним налаштуванням | `app/ai/release.py` |
