from __future__ import unicode_literals
from django.urls import re_path
from . import views

urlpatterns = [
    re_path(r'^contacts/$', views.contacts, name='contacts'),
    re_path(r'^licences/$', views.licences, name='licences'),
    re_path(r'^docs/$', views.documents, name='docs'),
    re_path(r'^info/$', views.info, name='info'),
    re_path(r'^results/', views.results, name='results'),
    re_path(r'^results_response/$', views.results_response, name='results_response'),
    re_path(r'^summary/$', views.SummarySend.as_view(), name='summary_send'),
    re_path(r'^summary_sent/$', views.summary_sent, name='summary_is_sent'),
    re_path(r'^vacancy/$', views.VacancyList.as_view(), name='vacancy_list'),
    re_path(r'^vacancy/(?P<pk>\d+)/$', views.VacancyInfo.as_view(), name='vacancy_detail'),
    re_path(r'^donors_info/$', views.donors_info, name='donors_info'),
    ]
