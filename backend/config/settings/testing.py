import os
import tempfile
from .base import *  # noqa: F401, F403

DEBUG = True
SECRET_KEY = "test-only-secret-key-not-used-in-production"

if not os.environ.get("USE_POSTGRES_FOR_TESTS"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CHROMA_MODE = "persistent"
CHROMA_PERSIST_DIRECTORY = tempfile.mkdtemp(prefix="healthsight_chroma_test_")
EMBEDDING_PROVIDER = "mock"
LLM_PROVIDER = "mock"
MEDIA_ROOT = tempfile.mkdtemp(prefix="healthsight_media_test_")
