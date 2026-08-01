"""Development settings."""
from .base import *  # noqa

DEBUG = True
ALLOWED_HOSTS = ['*']

SECRET_KEY = 'dev-secret-key-do-not-use-in-production'

DATABASES['default']['NAME'] = 'factoryos_dev'
DATABASES['default']['PASSWORD'] = 'factoryos_dev'

CORS_ALLOW_ALL_ORIGINS = True

CSRF_TRUSTED_ORIGINS = ['http://localhost:3000', 'http://127.0.0.1:3000', 'http://localhost:8000']

# Disable HTTPS requirements in dev
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_SSL_REDIRECT = False

# Use console email in dev
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Disable password validators in dev for easier testing
AUTH_PASSWORD_VALIDATORS = []

# Celery in-process (for dev)
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# Cache in filesystem for dev
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    },
    'filesystem': {
        'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',
        'LOCATION': BASE_DIR / 'cache',
    },
    'permissions': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'permission-cache',
        'TIMEOUT': 60,
    },
}

LOGGING['root']['level'] = 'DEBUG'
