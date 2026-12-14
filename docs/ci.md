# Пайплайн

Тут три дефекти, які були в `ci.yml` з виклику ЛР4. У кожному розділі спершу симптом, бо наступного разу шукатиму саме за ним.

## Дефект 1. Пайплайн не запускався на pull request

Що було не так. У `on:` стояв тільки `push` у `main`. На pull request CI взагалі не стартував, тож перевірити гілку до злиття було нічим, а в required checks не було б чого вибрати.

Як побачила. Відкрила PR #19, а в перевірках тільки «Перевірка курсу» і «Мутанти курсу». Жодного `lint`, `test` чи `build`, навіть червоного.

Як полагодила. Додала `pull_request:` у тригери поруч із `push` (коміт 1afca3d). Наступний push уже запустив CI на PR, прогін #29.

## Дефект 2. Job lint падав за 3 секунди

Що було не так. У job `lint` не було кроку `actions/checkout`. Кожен job стартує на чистій машині, тож без checkout там немає ні коду, ні `Makefile`, ні `pyproject.toml`.

Як побачила. У прогоні [#29](https://github.com/krtoxin/engineering-culture-2026-kn41/actions/runs/49390065151) `lint` почервонів за 3 секунди ще на кроці з Python. Повідомлення: `No file in ... matched to [**/requirements.txt or **/pyproject.toml] for pip. Make sure you have checked out the target repository`.

Як полагодила. Першим кроком у `lint` додала `uses: actions/checkout@v7`, як у двох інших job (коміт b8d761e).

## Дефект 3. Job test був зеленим з червоними тестами

Що було не так. На кроці `make test` стояло `continue-on-error: true`. Тести падали, а job однаково ставав зеленим. Найпідступніший з трьох, бо видимо нічого не ламав.

Як побачила. Навмисно зламала один свій тест (`== 70` замінила на `== 71`). У прогоні [#30](https://github.com/krtoxin/engineering-culture-2026-kn41/actions/runs/49390226206) `build` почервонів, а `test` лишився зеленим, хоча в анотації до нього `Process completed with exit code 2`.

Як полагодила. Прибрала `continue-on-error: true` (коміт d1d0a6a). У прогоні [#31](https://github.com/krtoxin/engineering-culture-2026-kn41/actions/runs/49391175175) з тим самим зламаним тестом `test` уже червоний. Після цього повернула тест назад.
