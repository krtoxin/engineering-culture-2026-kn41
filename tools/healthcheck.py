#!/usr/bin/env python3
"""Перевірка, що сервіс живий: стукає в /health і повертає код виходу.

    python3 tools/healthcheck.py http://127.0.0.1:8000

0, якщо /health відповів 200. 1, якщо відповів іншим кодом. 2, якщо сервіс
не відповів зовсім: порт закритий, таймаут, обрив з'єднання. Шлях /health
скрипт дописує сам, передавати треба тільки адресу.

Таймаут обов'язковий: перевірка, яка висить вічно, гірша за її відсутність.
Тільки стандартна бібліотека, щоб скрипт запускався будь-де без .venv.
"""

import sys
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 3


def check(base: str) -> int:
    url = base.rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        print(f"FAIL {url}: {error.code}")
        return 1
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        reason = getattr(error, "reason", error)
        print(f"DOWN {url}: {reason}")
        return 2
    if status != 200:
        print(f"FAIL {url}: {status}")
        return 1
    print(f"OK {url}: 200")
    return 0


def main() -> int:
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    return check(base)


if __name__ == "__main__":
    sys.exit(main())
