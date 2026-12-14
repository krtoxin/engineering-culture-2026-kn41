# Образ афіші подій. Локально збирається `make build`, у релізі його збирає release.yml.

FROM python:3.12-slim

WORKDIR /app

# Конфігурація приходить тільки зі змінних оточення, .env в образ не потрапляє.
# Тут лише те, без чого образ не працює: шлях до коду в src/ і адреса 0.0.0.0,
# бо 127.0.0.1 усередині контейнера ззовні недосяжна.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром до коду: поки requirements.txt не мінявся,
# шар береться з кешу і зміна коду не ставить їх заново.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Сервіс працює від звичайного користувача, а не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Той самий запуск, що й у make run: хост і порт беруться з оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]
