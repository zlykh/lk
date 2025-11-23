from __future__ import unicode_literals
from django.urls import re_path
from .views import ServicesView
from django.views.decorators.csrf import ensure_csrf_cookie

urlpatterns = [
    re_path(r'^$', ensure_csrf_cookie(ServicesView.as_view()), name='services'),
]
