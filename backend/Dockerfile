FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN useradd --system app
USER app

EXPOSE 8000
# One process with threads, because the login and hourly limits are counted in memory.
# The timeout must be longer than AI_TIMEOUT_SECONDS.
CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn config.wsgi --bind 0.0.0.0:8000 --workers 1 --threads 8 --timeout 120 --worker-tmp-dir /dev/shm"]
