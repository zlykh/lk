#Зависимости

* Установить docker: (https://docs.docker.com/engine/install/)

# Предварительная настройка

Создать файл .env в корне проекта

```bash
DIAGNOSTIKA_DEBUG=False
DIAGNOSTIKA_SECRET=<секрет для django>
DIAGNOSTIKA_EMAIL_HOST_PASSWORD=<пароль от почты для отправки писем>
DIAGNOSTIKA_DB_PASS=<пароль, который будет использоваться БД>
STATIC_DIR=./static
MEDIA_DIR=./media
HTML_DIR=./html
RESPONSES_DIR=./responses
QUERIES_DIR=./queries
LOGS_DIR=./logs
```

Скопировать дамп базы данных в postgres/dumb_db/dumpDB


## Настройка почты (при необходимости сменить текущую)

В django/diagnotstika_plus/setting_release.py найти строчку `# email sending settings` и
далее ввести параметры почтового ящика.
Пароль лучше передавать через .env.


## Настройка путей для результатов и статических файлов

В файле docker-compose.yaml:




# Запуск

В папке проекта выполнить:

```commandline
docker compose build 
docker compose up -d
```



