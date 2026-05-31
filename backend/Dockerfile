FROM python:3.12-slim

WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Копирование requirements.txt и установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование всего кода бэкенда
COPY . .

# Создание директории для статики
RUN python manage.py collectstatic --noinput || true

# Запуск сервера
CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000"]