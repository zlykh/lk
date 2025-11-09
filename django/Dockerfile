FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей
RUN apt-get update

RUN apt-get install -y gcc
RUN apt-get install -y   postgresql

# Копирование requirements
COPY requirements.txt .
RUN pip install -r requirements.txt

# Копирование проекта
COPY . .

# Создание статических файлов
#RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["uwsgi", "--ini", "uwsgi.ini"]