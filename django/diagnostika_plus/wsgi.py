"""
WSGI config for diagnostika_plus project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

if os.environ.get("DIAGNOSTIKA_DEBUG", "False") == "True":
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'diagnostika_plus.settings')
else:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'diagnostika_plus.setting_release')

application = get_wsgi_application()

