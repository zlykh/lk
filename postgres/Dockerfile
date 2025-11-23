FROM docker.io/postgres:15
ARG DIAG_DB_PASSWORD
COPY init.sql /docker-entrypoint-initdb.d/init.sql

RUN sed  "s/DIAG_DB_PASSWORD/$DIAG_DB_PASSWORD/g" /docker-entrypoint-initdb.d/init.sql