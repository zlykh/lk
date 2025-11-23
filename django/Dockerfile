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

EXPOSE 8000

CMD ["python diagnstika_plus/manage.py migrate"]
CMD ["python diagnstika_plus/manage.py collectstatic --noinput"]
CMD ["uwsgi", "--ini", "uwsgi.ini"]