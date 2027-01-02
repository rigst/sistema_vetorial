import os
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

ENV_PATH = BASE_DIR / ".env"
if ENV_PATH.exists():
    for line in ENV_PATH.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())

# O .env acima é lido em qualquer execução local, inclusive a da suíte — e ele
# traz o SENTRY_DSN de produção. Sem esta detecção, rodar os testes na máquina
# manda evento para o projeto Sentry real.
#
# Três detecções porque cada forma de rodar a suíte deixa um rastro diferente:
# `manage.py test` põe "test" no argv; `pytest` direto vira argv[0]; e
# `python -m pytest` (que é como o venv roda) tem argv[0] = "__main__.py" e só
# se denuncia pelo módulo importado.
IS_TEST = (
    "test" in sys.argv
    or Path(sys.argv[0]).name.startswith(("pytest", "py.test"))
    or "pytest" in sys.modules
)

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "").strip()

DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"

if not DEBUG and not SECRET_KEY:
    raise RuntimeError("Defina DJANGO_SECRET_KEY em producao.")

ALLOWED_HOSTS = [
    host for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if host
] or []


INSTALLED_APPS = [
    # O unfold precisa vir antes do admin: é assim que os templates dele
    # sobrescrevem os do django.contrib.admin.
    "unfold",
    "unfold.contrib.filters",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "fonts",
    "editor",
    "jobs",
    "estouros",
    "legal",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "config.middleware.SecurityHeadersMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # Depois do Authentication (precisa de request.user): nova versão dos
    # termos bloqueia o uso até ser aceita.
    "legal.middleware.AceiteObrigatorioMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context.app_shell",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


DATABASES = {
    "default": {
        "ENGINE": os.environ.get("DB_ENGINE", "django.db.backends.sqlite3"),
        "NAME": os.environ.get("DB_NAME", BASE_DIR / "db.sqlite3"),
        "USER": os.environ.get("DB_USER", ""),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""),
        "HOST": os.environ.get("DB_HOST", ""),
        "PORT": os.environ.get("DB_PORT", ""),
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"

USE_I18N = True
USE_TZ = True


STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = Path(
    os.environ.get("DJANGO_STATIC_ROOT", "/var/www/sistema_vetorial/shared/staticfiles")
)

MEDIA_URL = "/media/"
MEDIA_ROOT = Path(
    os.environ.get("DJANGO_MEDIA_ROOT", "/var/www/sistema_vetorial/shared/private_media")
)

# `"test" in sys.argv` sozinho só pega `manage.py test`, e sob pytest a
# guarda não fechava: a suíte gravava direto na mídia de produção. As duas
# primeiras condições são o mesmo idioma dos outros projetos (arq, finanças,
# orçamentos); a terceira cobre `python -m pytest`, onde o argv[0] é o
# `__main__.py` do pacote e o prefixo não bate. O pytest-django importa os
# settings depois que o pytest já está em sys.modules.
EXECUTANDO_TESTES = (
    "test" in sys.argv
    or Path(sys.argv[0]).name.startswith(("pytest", "py.test"))
    or "pytest" in sys.modules
)

if EXECUTANDO_TESTES:
    # A suíte grava fontes e PDFs de verdade. Apontando para a mídia de
    # produção, ela só roda como www-data — e ainda sujaria os arquivos reais.
    # Precisa vir antes de STORAGES, que congela o `location` na importação.
    MEDIA_ROOT = Path(tempfile.mkdtemp(prefix="vetorial-test-media-"))

STORAGES = {
    "default": {
        "BACKEND": "core.storage.PrivateMediaStorage",
        "OPTIONS": {
            "location": str(MEDIA_ROOT),
            "base_url": None,
        },
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "editor:list"

UNFOLD = {
    "SITE_TITLE": "StölbenVetorial",
    "SITE_HEADER": "StölbenVetorial",
    "SITE_SUBHEADER": "Administração",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": False,
    "COLORS": {
        # Verde-petróleo do tema do app.
        "primary": {
            "50": "236 246 245",
            "100": "205 232 229",
            "200": "160 210 205",
            "300": "110 184 177",
            "400": "63 152 144",
            "500": "31 122 114",
            "600": "24 101 94",
            "700": "20 82 77",
            "800": "18 66 62",
            "900": "16 55 52",
            "950": "8 32 30",
        },
    },
}

# Destino após o aceite nas telas do app `legal`.
LEGAL_REDIRECT_URL = "editor:list"

# View que cria a conta de visitante depois do aceite em /legal/aceite/.
LEGAL_VISITOR_ACTION = "core:criar_visitante"

# Conta de visitante: apagada ao sair, e também automaticamente depois deste
# prazo, para não sobreviver ao SESSION_COOKIE_AGE padrão (2 semanas) numa aba
# esquecida aberta sem logout explícito.
VISITOR_ACCOUNT_TTL_HOURS = int(os.environ.get("VISITOR_ACCOUNT_TTL_HOURS", "24"))

LOGOUT_REDIRECT_URL = "login"

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

FILE_RETENTION_DAYS = int(os.environ.get("FILE_RETENTION_DAYS", "7"))
# Estouros: arquivos por envio e por quanto tempo os resultados ficam guardados
# (são subproduto — o original está com quem enviou).
ESTOUROS_MAX_ARQUIVOS = int(os.environ.get("ESTOUROS_MAX_ARQUIVOS", "20"))
ESTOUROS_RETENCAO_DIAS = int(os.environ.get("ESTOUROS_RETENCAO_DIAS", "7"))

CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", CELERY_BROKER_URL)
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 60 * 30
CELERY_TASK_ALWAYS_EAGER = os.environ.get("CELERY_TASK_ALWAYS_EAGER", "0") == "1"
CELERY_TASK_EAGER_PROPAGATES = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_SECURE_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True

if "test" in sys.argv:
    # Sem isto, rodar a suíte com DEBUG=False faz o SecurityMiddleware devolver
    # 301 em todo request, e os testes falham por motivo de ambiente, não de
    # código.
    SECURE_SSL_REDIRECT = False

CSRF_TRUSTED_ORIGINS = [
    "https://vetorial.stolben.com",
    "https://www.vetorial.stolben.com",
]

ADMIN_PATH_PREFIX = "/admin/"

CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "img-src 'self' data: blob:; "
    "script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline'; "
    "font-src 'self' data:; "
    "object-src 'none'; "
    "frame-src 'self' blob:; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "form-action 'self'"
)

# Recursos do navegador que nenhuma tela usa ficam negados para a página e para
# qualquer iframe. Mesmo valor do resto da frota (o dracma manda pelo nginx).
# O app não grava áudio/vídeo nem pede localização: nada de getUserMedia,
# MediaRecorder ou geolocation nos templates e JS.
PERMISSIONS_POLICY = os.environ.get(
    "DJANGO_PERMISSIONS_POLICY",
    "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()",
).strip()

# Política exclusiva do admin. O 'unsafe-eval' é exigido pelo Alpine.js que o
# django-unfold usa: ele compila as expressões de `x-data`/`x-init` com
# `new Function()`, e o 'unsafe-inline' da política acima não cobre isso. Sem
# a concessão o painel carrega sem menu, abas nem tema. Ela fica presa ao
# /admin/, que só `is_staff` alcança.
CONTENT_SECURITY_POLICY_ADMIN = (
    "default-src 'self'; "
    "img-src 'self' data: blob:; "
    "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
    "style-src 'self' 'unsafe-inline'; "
    "font-src 'self' data:; "
    "object-src 'none'; "
    "frame-src 'self' blob:; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "form-action 'self'"
)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "padrao": {"format": "{asctime} {levelname} {name} {message}", "style": "{"},
    },
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "padrao"}},
    "root": {"handlers": ["console"], "level": os.getenv("DJANGO_LOG_LEVEL", "INFO")},
    "loggers": {
        "django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False},
    },
}

# ==============================================================================
# Monitoramento de erros (Sentry) — ativo só quando SENTRY_DSN está definido.
# ==============================================================================

SENTRY_DSN = os.getenv("SENTRY_DSN", "").strip()
if SENTRY_DSN and not IS_TEST:
    try:
        import sentry_sdk
        from django.core.exceptions import DisallowedHost
        from sentry_sdk.integrations.celery import CeleryIntegration
        from sentry_sdk.integrations.django import DjangoIntegration

        sentry_sdk.init(
            dsn=SENTRY_DSN,
            integrations=[DjangoIntegration(), CeleryIntegration()],
            environment=os.getenv("SENTRY_ENVIRONMENT", "production"),
            release=os.getenv("SENTRY_RELEASE") or None,
            traces_sample_rate=float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.0")),
            # O que o Sentry pode recolher junto do erro. O padrão do SDK 3 manda corpo de
            # formulário (senha inclusive), cookies e IP; aqui fica só o erro e o código.
            # As variáveis locais saem porque levam CPF, link com token e afins sem filtro.
            data_collection={
                "user_info": False,
                "cookies": {"mode": "off"},
                "http_headers": {"request": {"mode": "off"}},
                "http_bodies": [],
                "url_query_params": {"mode": "off"},
                "database_query_data": False,
                "queues": False,
                "gen_ai": {"inputs": False, "outputs": False},
                "mcp": {"inputs": False, "outputs": False},
                "stack_frame_variables": False,
            },
            ignore_errors=[DisallowedHost],
        )
    except Exception:
        # Pacote ausente ou integração indisponível (ex.: Celery não instalado):
        # seguimos sem monitoramento, sem quebrar o app.
        # O aviso vai para o journal: falha muda aqui é ficar sem alarme.
        import logging

        logging.getLogger(__name__).warning("Sentry não iniciou", exc_info=True)
