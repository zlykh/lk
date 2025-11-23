from django.urls import re_path
from . import views


urlpatterns = [
    re_path(r'^scheduler/$', views.ScheduleView.as_view(), name='scheduler'),
]