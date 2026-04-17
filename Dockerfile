FROM python:3.11-slim

WORKDIR /code

# Устанавливаем системные зависимости для работы с БД
RUN apt-get update && apt-get install -y libpq-dev gcc

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .