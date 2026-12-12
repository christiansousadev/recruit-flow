from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = "recruit-flow-ficticio-somente-local"
ALLOWED_HOSTS = ["localhost","127.0.0.1","testserver"]
ROOT_URLCONF = "config.urls"
INSTALLED_APPS = ["django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions",
                  "django.contrib.messages","django.contrib.staticfiles","vagas"]
MIDDLEWARE = ["django.contrib.sessions.middleware.SessionMiddleware","django.middleware.csrf.CsrfViewMiddleware",
              "django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware"]
DATABASES = {"default":{"ENGINE":"django.db.backends.postgresql","NAME":"recrutamento","USER":"postgres",
                        "HOST":"db","PASSWORD":"local_rh"}}
TEMPLATES = [{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR/"templates"],
              "APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request",
                  "django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "pt-br"
USE_TZ = True
TIME_ZONE = "America/Fortaleza"
LOGIN_URL = "/entrar/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = LOGIN_URL
SESSION_COOKIE_NAME = "recruit_sessao"
CSRF_COOKIE_NAME = "recruit_csrf"
CELERY_BROKER_URL = "redis://redis:6379/0"
CELERY_TASK_IGNORE_RESULT = True
STATIC_URL = "/static/"
