# encoding: utf-8

from django.contrib.auth.views import LoginView
from diagnostika_plus import common


class LoginViewWithCity(LoginView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add your custom context variables here
        context.update(common.get_default_context(self.kwargs['city_slug'], self.request))
        context['meta'] = {'title': 'Диагностика плюс - Авторизация'}
        return context
