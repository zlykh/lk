FROM docker.io/postgres:15
COPY init.sh /docker-entrypoint-initdb.d/init.sh

#RUN sed  "s/DIAG_DB_PASSWORD/$DIAG_DB_PASSWORD/g" /docker-entrypoint-initdb.d/init.sql