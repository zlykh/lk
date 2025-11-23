from __future__ import unicode_literals
from django.urls import re_path
from . import views


app_name = 'news'

urlpatterns = [
    re_path(r'^$', views.News.as_view(), name='list'),
    re_path(r'^(?P<slug>[-\w]+)/$', views.NewsDetail.as_view(), name='detail'),
]