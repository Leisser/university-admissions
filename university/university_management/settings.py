"""
Django settings for university_management project.
"""

import os
from pathlib import Path
from datetime import timedelta
from decouple import config
import dj_database_url

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-this-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=True, cast=bool)

# Allow ngrok domains in addition to localhost
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1,university_web,web', cast=lambda v: [s.strip() for s in v.split(',')])
# Add support for ngrok domains
ALLOWED_HOSTS += ['.ngrok-free.app', '.ngrok-free.dev', '.ngrok.io', '.ngrok.app']

# Application definition
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'drf_spectacular',
    'corsheaders',
    'django_celery_beat',
    'django_celery_results',
    'health_check',
    'health_check.db',
    'health_check.cache',
    'health_check.storage',
    'graphene_django',  # GraphQL
    # Pure default Django admin - no customizations
]

LOCAL_APPS = [
    'core',
    'admissions',
    'accounts',
    'finance',
    'complaints',
    'academics.apps.AcademicsConfig',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'core.middleware.CSRFExemptMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'university_management.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'university_management.wsgi.application'

# Database - PostgreSQL only as per user requirements
DATABASES = {
    'default': dj_database_url.config(
        default=config('DATABASE_URL', default='postgresql://postgres:password@localhost:5432/university_management')
    )
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = '/app/staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'static' / 'dashboard',  # Dashboard build output
    BASE_DIR / 'static' / 'studentportal',  # Student portal build output
]

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Custom User Model
AUTH_USER_MODEL = 'core.User'

# Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_THROTTLE_CLASSES': [
        'academics.api.throttling.UserBurstRateThrottle',
        'academics.api.throttling.UserSustainedRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon_burst': '10/min',
        'anon_sustained': '100/hour',
        'user_burst': '60/min',
        'user_sustained': '1000/hour',
        'student': '500/hour',
        'faculty': '2000/hour',
        'admin': '5000/hour',
        'write_ops': '100/hour',
        'bulk_ops': '10/hour',
    },
}

# drf-spectacular settings
SPECTACULAR_SETTINGS = {
    'TITLE': 'University Management API',
    'DESCRIPTION': 'API for University Management System',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'TAGS': [
        {'name': 'Authentication', 'description': 'User authentication and session management'},
        {'name': 'Universities', 'description': 'University management operations'},
        {'name': 'Accounts', 'description': 'User account management'},
        {'name': 'Roles & Permissions', 'description': 'Role and permission management'},
        {'name': 'Students', 'description': 'Student management operations'},
        {'name': 'Programs', 'description': 'Academic program management'},
        {'name': 'Intakes', 'description': 'Program intake management'},
        {'name': 'Applications', 'description': 'Student application management'},
        {'name': 'Admissions', 'description': 'Admission process management'},
        {'name': 'Seasons', 'description': 'Academic season management'},
        {'name': 'Finance', 'description': 'Financial operations and fee management'},
        {'name': 'Reports', 'description': 'Reporting and analytics'},
        {'name': 'System', 'description': 'System administration and health checks'},
    ],
    'TAG_GROUPS': [
        {
            'name': 'Core Management',
            'tags': ['Universities', 'Accounts', 'Roles & Permissions', 'System']
        },
        {
            'name': 'Academic Operations',
            'tags': ['Students', 'Programs', 'Intakes', 'Seasons']
        },
        {
            'name': 'Admission Process',
            'tags': ['Applications', 'Admissions']
        },
        {
            'name': 'Business Operations',
            'tags': ['Finance', 'Reports']
        },
        {
            'name': 'User Management',
            'tags': ['Authentication']
        }
    ]
}

# Ngrok URL from environment variable
NGROK_URL = config('NGROK_URL', default='')

# CORS settings
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",  # Dashboard production
    "http://127.0.0.1:3001",
    "http://localhost:3002",  # Student portal production
    "http://127.0.0.1:3002",
    "http://localhost:5173",  # Vite dev server (dashboard)
    "http://127.0.0.1:5173",
    "http://localhost:5174",  # Vite dev server (student portal)
    "http://127.0.0.1:5174",
    "http://localhost:5175",  # Vite dev server (faculty portal)
    "http://127.0.0.1:5175",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:80",    # Nginx proxy
    "http://127.0.0.1:80",
    "http://localhost",       # Add localhost without port
    "http://127.0.0.1",      # Add 127.0.0.1 without port
]

# Add ngrok URLs dynamically
if NGROK_URL:
    CORS_ALLOWED_ORIGINS.append(NGROK_URL)
    # Also add https version
    if NGROK_URL.startswith('http://'):
        CORS_ALLOWED_ORIGINS.append(NGROK_URL.replace('http://', 'https://'))
    elif NGROK_URL.startswith('https://'):
        CORS_ALLOWED_ORIGINS.append(NGROK_URL.replace('https://', 'http://'))

CORS_ALLOW_CREDENTIALS = True

# Allow all origins only in DEBUG mode (development)
# In production, use CORS_ALLOWED_ORIGINS list
CORS_ALLOW_ALL_ORIGINS = config('CORS_ALLOW_ALL_ORIGINS', default=DEBUG, cast=bool)

# Add production CORS origins from environment variable if provided
CORS_ALLOWED_ORIGINS_ENV = config('CORS_ALLOWED_ORIGINS', default='', cast=str)
if CORS_ALLOWED_ORIGINS_ENV:
    # Split comma-separated origins and add to list
    production_origins = [origin.strip() for origin in CORS_ALLOWED_ORIGINS_ENV.split(',') if origin.strip()]
    CORS_ALLOWED_ORIGINS.extend(production_origins)

# CSRF settings
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",  # Dashboard production
    "http://127.0.0.1:3001",
    "http://localhost:3002",  # Student portal production
    "http://127.0.0.1:3002",
    "http://localhost:5173",  # Vite dev server (dashboard)
    "http://127.0.0.1:5173",
    "http://localhost:5174",  # Vite dev server (student portal)
    "http://127.0.0.1:5174",
    "http://localhost:5175",  # Vite dev server (faculty portal)
    "http://127.0.0.1:5175",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:80",    # Nginx proxy
    "http://127.0.0.1:80",
    "http://localhost",       # Add localhost without port
    "http://127.0.0.1",      # Add 127.0.0.1 without port
]

# Add ngrok URLs dynamically from environment variable
if NGROK_URL:
    CSRF_TRUSTED_ORIGINS.append(NGROK_URL)
    # Also add https version
    if NGROK_URL.startswith('http://'):
        CSRF_TRUSTED_ORIGINS.append(NGROK_URL.replace('http://', 'https://'))
    elif NGROK_URL.startswith('https://'):
        CSRF_TRUSTED_ORIGINS.append(NGROK_URL.replace('https://', 'http://'))

# Allow all CSRF for development (disable in production)
CSRF_COOKIE_SECURE = False
CSRF_COOKIE_SAMESITE = 'Lax'

# Login/Logout URLs
LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'

# Email settings (for production)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')

# Security settings for production
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# =============================================================================
# REDIS CONFIGURATION
# =============================================================================

# Redis URL
REDIS_URL = config('REDIS_URL', default='redis://localhost:6379/0')

# Cache Configuration
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'PASSWORD': config('REDIS_PASSWORD', default=''),
            'CONNECTION_POOL_KWARGS': {
                'max_connections': 50,
                'retry_on_timeout': True,
            },
            'COMPRESSOR': 'django_redis.compressors.zlib.ZlibCompressor',
            'SERIALIZER': 'django_redis.serializers.json.JSONSerializer',
        },
        'KEY_PREFIX': 'university',
        'TIMEOUT': 300,  # 5 minutes default timeout
    },
    'sessions': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'PASSWORD': config('REDIS_PASSWORD', default=''),
        },
        'KEY_PREFIX': 'university_sessions',
        'TIMEOUT': 86400,  # 24 hours for sessions
    },
    'api': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'PASSWORD': config('REDIS_PASSWORD', default=''),
        },
        'KEY_PREFIX': 'university_api',
        'TIMEOUT': 600,  # 10 minutes for API cache
    }
}

# Session Configuration
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'sessions'
SESSION_COOKIE_AGE = 86400  # 24 hours
SESSION_SAVE_EVERY_REQUEST = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# =============================================================================
# CELERY CONFIGURATION
# =============================================================================

# Celery Configuration
CELERY_BROKER_URL = config('CELERY_BROKER_URL', default=REDIS_URL)
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default=REDIS_URL)
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
CELERY_ENABLE_UTC = True

# Celery Beat Configuration
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'

# Celery Task Configuration
CELERY_TASK_ALWAYS_EAGER = config('CELERY_TASK_ALWAYS_EAGER', default=False, cast=bool)
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_TASK_IGNORE_RESULT = False
CELERY_TASK_STORE_EAGER_RESULT = True
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30 minutes
CELERY_TASK_SOFT_TIME_LIMIT = 25 * 60  # 25 minutes
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_WORKER_MAX_TASKS_PER_CHILD = 1000

# Celery Result Configuration
CELERY_RESULT_EXPIRES = 3600  # 1 hour
CELERY_RESULT_CACHE_MAX = 10000
CELERY_RESULT_BACKEND_MAX_RETRIES = 10

# Celery Monitoring
CELERY_SEND_TASK_EVENTS = True
CELERY_TASK_SEND_SENT_EVENT = True

# =============================================================================
# CACHEOPS CONFIGURATION (Advanced Redis Caching)
# =============================================================================

CACHEOPS_REDIS = REDIS_URL
CACHEOPS_DEFAULTS = {
    'timeout': 60 * 60  # 1 hour
}
CACHEOPS = {
    'core.*': {'ops': 'all', 'timeout': 60 * 15},  # 15 minutes
    'admissions.*': {'ops': 'all', 'timeout': 60 * 30},  # 30 minutes
    'finance.*': {'ops': 'all', 'timeout': 60 * 60},  # 1 hour
    'accounts.*': {'ops': 'all', 'timeout': 60 * 15},  # 15 minutes
}

# =============================================================================
# RATE LIMITING CONFIGURATION
# =============================================================================

RATELIMIT_USE_CACHE = 'default'
RATELIMIT_VIEW = 'django_ratelimit.views.RatelimitView'

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'formatter': 'verbose',
        },
        'celery_file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'celery.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
        'celery': {
            'handlers': ['celery_file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
        'university_management': {
            'handlers': ['file', 'console'],
            'level': 'DEBUG',
            'propagate': True,
        },
    },
}

# Create logs directory if it doesn't exist
import os
os.makedirs(BASE_DIR / 'logs', exist_ok=True)

# =============================================================================
# ADMIN INTERFACE CONFIGURATION
# =============================================================================

# Admin Interface Settings
# Using default Django admin settings

# =============================================================================
# SESSION CONFIGURATION
# =============================================================================

# Session settings to keep sessions active for a very long time
SESSION_COOKIE_AGE = 365 * 24 * 60 * 60  # 1 year in seconds (very long session)
SESSION_EXPIRE_AT_BROWSER_CLOSE = False  # Keep session even when browser is closed
SESSION_SAVE_EVERY_REQUEST = True  # Save session on every request to keep it alive
SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
SESSION_COOKIE_HTTPONLY = True  # Prevent JavaScript access to session cookie
SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection

# =============================================================================
# GRAPHQL CONFIGURATION
# =============================================================================

GRAPHENE = {
    'SCHEMA': 'academics.api.schema.schema',
    'MIDDLEWARE': [
        'graphql_jwt.middleware.JSONWebTokenMiddleware',
    ],
    'RELAY_CONNECTION_ENFORCE_FIRST_OR_LAST': True,
    'RELAY_CONNECTION_MAX_LIMIT': 100,
    'CAMELCASE_ERRORS': True,
    'DJANGO_CHOICE_FIELD_ENUM_V3_NAMING': True,
}

# GraphQL JWT Settings
GRAPHQL_JWT = {
    'JWT_VERIFY_EXPIRATION': True,
    'JWT_EXPIRATION_DELTA': timedelta(minutes=60),
    'JWT_REFRESH_EXPIRATION_DELTA': timedelta(days=7),
    'JWT_AUTH_HEADER_PREFIX': 'Bearer',
}
