#!/bin/bash

source ./.env

mkdir -p $STATIC_DIR $MEDIA_DIR $HTML_DIR $RESPONSES_DIR $QUERIES_DIR $LOGS_DIR
docker compose build
docker compose up -d