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

## Де логи

Контейнер, останні 100 рядків і далі наживо:

```bash
docker logs --tail 100 -f afisha
```

`make run` пише логи в той самий термінал, окремого файла немає.

Рядок старту виглядає так: `Стартує Starter Service, оточення production`.
Якщо після «оточення» порожньо, не задана `APP_ENV`.

## Як відкотити реліз

Повний порядок з прикладом розібраний у [docs/rollback.md](rollback.md).
Починається він з запуску попереднього тега:

```bash
docker rm -f afisha
docker run -d --name afisha -p 8000:8000 ghcr.io/krtoxin/engineering-culture-2026-kn41:v0.1.0
```

Після цього `curl http://127.0.0.1:8000/health` має показати `"version": "0.1.0"`.
