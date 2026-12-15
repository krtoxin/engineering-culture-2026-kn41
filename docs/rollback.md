# Відкат 0.1.1 на 0.1.0

## Що сталось

15 грудня 2026 о 00:04:12 запустила свіжий реліз 0.1.1 тією самою командою, що й 0.1.0, змінила тільки тег:

~~~bash
docker run --rm -p 8000:8000 ghcr.io/krtoxin/engineering-culture-2026-kn41:v0.1.1
~~~

Контейнер прожив пару секунд і завершився з кодом 3. Лог дослівно:

~~~
Стартує Starter Service, оточення 
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
~~~

## Як зрозуміли

Причину видно з одного рядка:

~~~
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
~~~

На це пішло кілька секунд, бо помилка прямо називає змінну. Ще раніше натякав перший рядок: після «оточення» порожньо. Процес стартував, застосунок почав підніматись і впав на перевірці оточення, тому тести, які сервер не піднімають, цього не бачили.

## Що зробили

Спершу повернула робочу версію, розбиратись потім. Відкат це той самий запуск з попереднім тегом:

~~~bash
docker run -d --name afisha -p 8000:8000 ghcr.io/krtoxin/engineering-culture-2026-kn41:v0.1.0
curl http://127.0.0.1:8000/health
~~~

Відповідь о 00:04:21:

~~~
{"status":"ok","version":"0.1.0"}
~~~

Від першого запуску 0.1.1 (00:04:12) до зеленого `/health` на 0.1.0 (00:04:21) минуло 9 секунд, тобто 0.15 хвилини. Так швидко, бо команди були заготовлені в скрипті, а образ 0.1.0 уже лежав локально. Якби шукати команду руками, вийшло б хвилини 1-2.

## Що далі

Код 0.1.1 справний, бракувало конфігурації. Той самий образ стартує так:

~~~bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/krtoxin/engineering-culture-2026-kn41:v0.1.1
~~~

`/health` віддає `{"status":"ok","version":"0.1.1"}`, у лозі `Стартує Starter Service, оточення production`. Артефакт не змінився, змінилось лише оточення. У README тепер стоїть саме ця команда, з `v0.1.1` і `-e APP_ENV=production`.

## Що зробили б інакше

Release notes 0.1.1 мали починатися з попередження, що без `APP_ENV` сервіс не стартує, і з готовою командою запуску. Розділ Changed про це каже, але версія виглядає як дрібний патч, і його легко проскочити. Ще варто додати в CI крок, який запускає зібраний образ і перевіряє `/health`: тести були зелені, а така перевірка спіймала б падіння ще в pull request.
