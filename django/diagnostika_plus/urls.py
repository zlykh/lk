#encoding: utf-8
from __future__ import unicode_literals
from django.conf.urls import include
from django.urls import re_path 
from django.contrib import admin
import services.views
import doctors.views
import home.views
from django.conf.urls.static import static
from django.conf import settings
from django.contrib.sitemaps.views import sitemap
from seo.sitemaps import IndexPageSitemap, NewsSitemap, StaticViewSitemap, NewsListSitemap, DoctorsSchedulerSitemap

sitemaps = {
    'index': IndexPageSitemap,
    'news': NewsSitemap,
    'static': StaticViewSitemap,
    'news-list': NewsListSitemap,
    'doctor-scheduler': DoctorsSchedulerSitemap
}


admin.site.site_header = "Администрирование Диагностики-плюс"
urlpatterns = [
    re_path(r'^admin/', admin.site.urls),
    re_path(r'^chaining/', include('smart_selects.urls')),
    re_path(r'^$', home.views.index, name='index'),
    re_path(r'^tinymce/', include('tinymce.urls')),
    re_path(r'^api/search_service/$', services.views.handler_search_ajax),
    re_path(r'^api/info_service/$', services.views.handler_info_service_ajax),
    re_path(r'^api/add_to_cart/$', services.views.handler_cart),
    re_path(r'^api/doctor_info/$', doctors.views.get_doctor_info),
    re_path(r'^(?P<city_slug>[a-z]+)/', include('auth_engine.urls')),
    re_path(r'^(?P<city_slug>[a-z]+)/services/', include('services.urls')),
    re_path(r'^(?P<city_slug>[a-z]+)/news/', include('flatpage.urls')),
    re_path(r'^(?P<city_slug>[a-z]+)/', include('information.urls')),
    re_path(r'^(?P<city_slug>[a-z]+)/', include('doctors.urls')),
    re_path(r'^(?P<city_slug>[a-z]+)/$', home.views.index_city, name='index_city'),
    re_path(r'^sitemap\.xml$', sitemap, {'sitemaps': sitemaps},
          name='django.contrib.sitemaps.views.sitemap')


    ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
