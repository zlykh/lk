FROM docker.io/httpd:2.4

RUN apt-get update && apt-get install -y \
    libapache2-mod-geoip \
    && rm -rf /var/lib/apt/lists/*

# Копирование конфигурации
COPY diagnostika-plus.conf /usr/local/apache2/conf/extra/diagnostika-plus.conf
COPY GeoIP.dat /GeoIP.dat
COPY IpCity.dat /IpCity.dat


# Включение virtual hosts
RUN echo "LoadModule proxy_module modules/mod_proxy.so" >> /usr/local/apache2/conf/httpd.conf
RUN echo "LoadModule proxy_uwsgi_module modules/mod_proxy_uwsgi.so" >> /usr/local/apache2/conf/httpd.conf
RUN echo "LoadModule geoip_module /usr/lib/apache2/modules/mod_geoip.so" >> /usr/local/apache2/conf/httpd.conf
RUN echo "Include /usr/local/apache2/conf/extra/diagnostika-plus.conf" >> /usr/local/apache2/conf/httpd.conf

RUN apt-get update && apt-get install -y openssl

EXPOSE 80 443