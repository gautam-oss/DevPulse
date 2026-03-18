"""Test settings — fast, no side effects."""
from .base import *  # noqa: F403
import environ

env = environ.Env()

DEBUG = False
SECRET_KEY = "test-secret-key-not-for-production"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("TEST_DB_NAME", default="devpulse_test"),
        "USER": env("TEST_DB_USER", default="devpulse"),
        "PASSWORD": env("TEST_DB_PASSWORD", default="devpulse"),
        "HOST": env("TEST_DB_HOST", default="localhost"),
        "PORT": env("TEST_DB_PORT", default="5432"),
    }
}

CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

CELERY_TASK_ALWAYS_EAGER = True  # run tasks synchronously in tests
CELERY_TASK_EAGER_PROPAGATES = True

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
