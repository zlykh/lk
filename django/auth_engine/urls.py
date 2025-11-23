from django.urls import re_path
from .views import LoginViewWithCity

urlpatterns = [
    re_path(r'^login/$', LoginViewWithCity.as_view(), name='login'),
]