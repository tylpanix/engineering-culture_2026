# Базовий образ використовує Debian slim, щоб зменшити розмір артефакту.

FROM python:3.12-slim

WORKDIR /app

# У контейнер потрапляють лише код і зафіксовані залежності. Конфігурацію
# задаємо через середовище, щоб не пакувати локальний .env в образ.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності копіюються окремо від коду: Docker кешує цей шар, якщо змінюється
# лише застосунок.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Окремий користувач обмежує права процесу в контейнері.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Порт відкрито для доступу з хоста, а команда запускає той самий app entrypoint,
# що й локальна команда make run.
EXPOSE 8000
CMD ["python", "-m", "app"]
