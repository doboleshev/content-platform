"""
WSGI config for content_platform project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'content_platform.settings')

application = get_wsgi_application()
