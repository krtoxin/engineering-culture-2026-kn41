[![CI](https://github.com/krtoxin/engineering-culture-2026-kn41/actions/workflows/ci.yml/badge.svg)](https://github.com/krtoxin/engineering-culture-2026-kn41/actions/workflows/ci.yml)

# Афіша подій

## Призначення

Невеликий веб-сервіс, де зібрані події студентського життя: лекції гостей,
майстер-класи, кіновечори, турніри, зустрічі клубів. Організатор додає подію з
назвою, описом і статусом, а студенти переглядають список або відкривають
одну подію окремо. Зараз це API без інтерфейсу: запити робляться через `curl`
або через сторінку `/docs`, яку FastAPI генерує сам.

| Запит | Що робить |
| --- | --- |
| `GET /health` | перевірка, що сервіс живий |
| `GET /items` | список усіх подій в афіші |
| `GET /items?q=кіно` | події, в назві яких є слово «кіно», регістр не важливий |
| `GET /items?status=new` | тільки події з таким статусом: `new`, `in_progress` або `done` |
| `GET /items?sort=-created_at` | спершу нові події, без `-` спершу старі (так за замовчуванням) |
| `POST /items` | додати подію |
| `GET /items/{id}` | одна подія за її номером, 404 якщо такої немає |
| `PATCH /items/{id}` | змінити назву, опис або статус події, решта полів лишається як була, 404 якщо такої немає |
| `DELETE /items/{id}` | прибрати подію, тільки з ключем адміністратора в заголовку `X-Admin-Key` |
| `GET /summary` | текстове зведення для розсилки, тільки з ключем у заголовку `X-Internal-Key` |
| `GET /reports/summary` | скільки подій у кожному статусі |
| `GET /reports/export.csv` | усі події у CSV, копія лягає в `exports/`; `?filename=назва.csv` задає ім'я копії, тільки ім'я без шляху |

У кожної події є назва (`title`, від 1 до 200 символів), опис (`description`)
і статус: `new` (подія попереду), `in_progress` (йде зараз), `done` (минула).
Поле `created_at` сервіс ставить сам, це момент, коли подію додали.

Події зберігаються в пам'яті, тому після перезапуску список знову порожній.
Репозиторій публічний, усі події в прикладах вигадані.

## Вимоги

- Python 3.12 або новіший
- GNU `make`
- `git`
- Docker 24 або новіший, тільки для запуску з готового образу і `make build`

Якщо `make` не ставиться (найчастіше на Windows), найпростіше працювати в
GitHub Codespaces: на сторінці репозиторію «Code», вкладка «Codespaces»,
«Create codespace on main». Там уже є Python, `make`, Docker і залежності.

## Запуск

```bash
git clone https://github.com/krtoxin/engineering-culture-2026-kn41.git
cd engineering-culture-2026-kn41
cp .env.example .env
echo "APP_ENV=local" >> .env
make run
```

`APP_ENV` обов'язкова: без неї сервіс пише в лог `Змінна оточення APP_ENV не
задана` і не стартує, тому `.env` створюється до `make run`, а не після.
Порожній рядок `APP_ENV=` з шаблону лишається вище, це нормально: діє нижній.

У Codespaces репозиторій уже склонований і залежності вже стоять, тому там
починайте одразу з `cp .env.example .env`, без `git clone` і `cd`.
Перший запуск сам створює `.venv` і ставить залежності, це десь хвилина.
`make run` займає термінал і перезапускає сервіс, коли змінюється код.

Перевірити, що сервіс живий, з другого терміналу:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

Додати подію і подивитись список:

```bash
curl -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -d '{"title": "Вечір настільних ігор", "description": "Приносьте свої ігри"}'

curl http://127.0.0.1:8000/items
```

### З готового образу

Якщо Python ставити не хочеться, сервіс піднімається з релізу. Потрібен лише
Docker:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/krtoxin/engineering-culture-2026-kn41:v0.1.1
```

Перевірка та сама, `curl http://127.0.0.1:8000/health`. На Mac з Apple Silicon
додайте `--platform linux/amd64` одразу після `run`. Що змінилось між версіями,
є в [CHANGELOG.md](CHANGELOG.md), а як відкотитись на попередню, в
[docs/rollback.md](docs/rollback.md).

## Конфігурація

Усі налаштування сервіс читає з оточення в `src/app/config.py`. Локально вони
лежать у `.env`, який робиться з `.env.example` (див. «Запуск»). `.env` у git не
потрапляє, він є в `.gitignore`. Порожнє значення означає «взяти за
замовчуванням».

| Змінна | Що робить | За замовчуванням |
| --- | --- | --- |
| `APP_ENV` | назва оточення, без неї сервіс не стартує | немає, обов'язкова |
| `APP_NAME` | назва сервісу на сторінці `/docs` і в повідомленні при старті | `Starter Service` |
| `APP_HOST` | на якій адресі слухає сервіс | `127.0.0.1` (в образі `0.0.0.0`) |
| `APP_PORT` | порт, змініть, якщо 8000 уже зайнятий | `8000` |
| `APP_LOG_LEVEL` | рівень логів uvicorn: `debug`, `info`, `warning`, `error` | `info` |
| `APP_RELOAD` | перезапуск при зміні коду, `1` вмикає (`make run` вмикає сам) | `0` |
| `INTERNAL_API_KEY` | ключ для `GET /summary`, без нього ендпойнт віддає 503 | немає |
| `ADMIN_API_KEY` | ключ для `DELETE /items/{id}`, без нього видалення віддає 503 | немає |

Ключ можна згенерувати так:

```bash
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
```

## Тести

```bash
make test
```

У відповідь pytest прогоняє тести з `tests/` і закінчується рядком виду
`N passed in 0.9s`, де `N` це кількість тестів на поточному `main`, а час
залежить від машини. Слів `failed` і `error` там бути не повинно. Лінтер запускається
окремо, `make lint`, і на чистому клоні він теж зелений.

Інші цілі Makefile:

```
make install   створити .venv і поставити залежності
make build     зібрати Docker-образ starter-service:dev
make clean     прибрати .venv і кеші
```

## Документація

- сайт документації: https://krtoxin.github.io/engineering-culture-2026-kn41/
- усі документи лежать у [docs/](docs/): runbook, рішення в `docs/adr/`,
  відкат релізу, безпека
- [CONTRIBUTING.md](CONTRIBUTING.md), як я працюю з гілками і pull request
- API наживо: http://127.0.0.1:8000/docs, коли сервіс запущений

Код лежить у `src/app/`:

- `main.py` ендпойнти `/health`, `/items` і `/metrics`
- `models.py` модель події, `storage.py` сховище в пам'яті
- `config.py` змінні оточення, `__main__.py` запуск через `python -m app`
- `summary.py` службове `/summary`, `reports.py` звіти `/reports/*`
- `observability.py` JSON-логи і лічильники для `/metrics`
- `archive.py` вікно останніх звернень до списку для майбутньої статистики

Тести в `tests/`,
успадкований модуль `legacy/pricing.py` з тестами в `tests/legacy`.
