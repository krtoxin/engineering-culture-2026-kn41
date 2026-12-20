# Runbook

Афіша подій. Порт 8000, перевірка `/health`.

## Як запустити

З релізу, у фоні і з іменем, щоб потім знайти логи:

```bash
docker run -d --name afisha -p 8000:8000 -e APP_ENV=production ghcr.io/krtoxin/engineering-culture-2026-kn41:v0.1.1
```

З коду (у теці репозиторію, `.env` з `APP_ENV=local` уже лежить):

```bash
make run
```

Контейнер з таким іменем уже є і заважає:

```bash
docker rm -f afisha
```

## Як перевірити, що сервіс живий

```bash
curl http://127.0.0.1:8000/health
```

Очікувано:

```json
{"status":"ok","version":"0.1.1"}
```

`curl: (7) Failed to connect` означає, що процес не слухає порт: дивись логи.
Чи живий контейнер:

```bash
docker ps --filter name=afisha
```

Те саме одним кодом виходу (0 живий, 1 відповідає не 200, 2 не відповідає):

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
```

Стан сервісу в числах, скільки запитів, скільки 5xx, розбивка за кодами і p95:

```bash
curl http://127.0.0.1:8000/metrics
```

Лічильники живуть у пам'яті і після перезапуску починаються з нуля.

## Де логи

Контейнер, останні 100 рядків і далі наживо:

```bash
docker logs --tail 100 -f afisha
```

`make run` пише логи в stdout, тобто в той самий термінал. Щоб мати файл:

```bash
make run > service.log 2>&1
```

Логи в коді з `main` це один рядок JSON на подію (в образі v0.1.1 ще старий
текстовий формат). У кожному запиті є `ts` в UTC, `level`, `request_id`,
`method`, `path`, `status`, `duration_ms`. Той самий `request_id` клієнт
отримує в заголовку `X-Request-ID`. Усі невдалі запити:

```bash
grep -E '"level": "(warning|error)"' service.log
```

Один запит за id зі скарги:

```bash
grep '"request_id": "36f0c16fb246"' service.log
```

Рядок старту: `"event": "service.start"` з полем `app_env`. Якщо сервіс одразу
падає з `Змінна оточення APP_ENV не задана`, не задана `APP_ENV`.

## Як відкотити реліз

Повний порядок з прикладом розібраний у [docs/rollback.md](rollback.md).
Починається він з запуску попереднього тега:

```bash
docker rm -f afisha
docker run -d --name afisha -p 8000:8000 ghcr.io/krtoxin/engineering-culture-2026-kn41:v0.1.0
```

Після цього `curl http://127.0.0.1:8000/health` має показати `"version": "0.1.0"`.
