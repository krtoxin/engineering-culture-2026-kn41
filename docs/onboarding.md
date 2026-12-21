# Onboarding

## Звіти, які написала я

Таблиці ротації в курсі немає, тому спершу проходила запасний проєкт курсу, а
потім обмінялась звітами з одногрупником.

Проєкт: https://github.com/LyahovchukSergiy/sensor-log
Звіт: https://github.com/LyahovchukSergiy/sensor-log/issues/31
Час проходу: 17 хвилин.

Чистий клон у Codespace. Застрягла на чотирьох місцях: `npm ci` без lockfile,
`docker build` до появи `config.json`, недокументований `SENSOR_LOG_TOKEN` з
портом 4000 замість 8080 і заголовок `X-Sensor-Token` для `POST /readings`.

Проєкт: https://github.com/propop0/engineering-culture-2026-novachok
Звіт: https://github.com/propop0/engineering-culture-2026-novachok/issues/39
Час проходу: 7 хвилин.

Головне: `make run` падав, бо `APP_ENV` у `.env.example` порожня, а README
називав `local` значенням за замовчуванням. Ще розходились версія в `/health`
і кількість тестів, а Docker у тому Codespace немає.

## Зауваження про мій README

Звіт: https://github.com/krtoxin/engineering-culture-2026-kn41/issues/56
Час проходу: близько 6 хвилин.

Що виправила:

- `.env.example`: над `APP_ENV=` тепер коментар, що змінна обов'язкова, і що
  робити з двома рядками `APP_ENV` після команди з README. Значення в шаблон не
  вписувала, бо там мають бути тільки ключі. Перевірила, що з двома рядками
  сервіс бере нижній, `local`.
- README, «Тести»: замість застарілого `61 passed` написано, як виглядає рядок,
  без фіксованого числа, бо тестів уже 74 і далі буде більше.
- `pyproject.toml`: версія пакета `0.1.1`, як у `/health` і в релізі.
- README, «Документація»: перелічені всі модулі `src/app/`, разом із
  `summary.py`, `reports.py`, `observability.py` і `archive.py`.
- README, «Запуск»: примітка для Codespaces, що репозиторій там уже склонований
  і починати треба з `cp .env.example .env`.
