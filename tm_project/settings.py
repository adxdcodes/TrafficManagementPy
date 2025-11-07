import os
from pathlib import Path
from dotenv import load_dotenv

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env file
load_dotenv(BASE_DIR / '.env')

# Quick-start development settings - keep the secret key used in production secret!
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'dev-secret-key-change-this-in-production')

DEBUG = os.environ.get('DJANGO_DEBUG', '1') == '1'

ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '*').split(',')

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'channels',
    'processor',
]

# Add GIS support only if enabled
if os.environ.get('ENABLE_GIS', '0') == '1':
    INSTALLED_APPS.extend([
        'django.contrib.gis',  # Enable GeoDjango
        'rest_framework_gis',  # GIS support for DRF
    ])

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'tm_project.urls'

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

ASGI_APPLICATION = 'tm_project.asgi.application'

# Channels config (Redis URL configurable via REDIS_URL)
# Default to localhost for developer host processes. Docker compose may set REDIS_URL=redis://redis:6379/0 when running in containers.
REDIS_URL = os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379/0')
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [REDIS_URL],
        },
    },
}

WSGI_APPLICATION = 'tm_project.wsgi.application'

# Database Configuration
if os.environ.get('USE_SUPABASE_DB', '0') == '1':
    # Supabase PostgreSQL Database (recommended)
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ.get('SUPABASE_DB_NAME', 'postgres'),
            'USER': os.environ.get('SUPABASE_DB_USER', 'postgres'),
            'PASSWORD': os.environ.get('SUPABASE_DB_PASSWORD'),
            'HOST': os.environ.get('SUPABASE_DB_HOST'),
            'PORT': os.environ.get('SUPABASE_DB_PORT', '5432'),
            'OPTIONS': {
                'sslmode': 'require',
            },
        }
    }
elif os.environ.get('USE_POSTGIS', '0') == '1':
    # PostgreSQL with PostGIS (full GIS setup)
    DATABASES = {
        'default': {
            'ENGINE': 'django.contrib.gis.db.backends.postgis',
            'NAME': os.environ.get('POSTGRES_DB', 'raipur_traffic'),
            'USER': os.environ.get('POSTGRES_USER', 'postgres'),
            'PASSWORD': os.environ.get('POSTGRES_PASSWORD', 'postgres'),
            'HOST': os.environ.get('POSTGRES_HOST', 'localhost'),
            'PORT': os.environ.get('POSTGRES_PORT', '5432'),
        }
    }
else:
    # SQLite fallback (development)
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# Password validation
AUTH_PASSWORD_VALIDATORS = []

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_L10N = True
USE_TZ = True

# Static and media files
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# REST framework defaults
REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
    ),
}

# Celery Configuration
CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', REDIS_URL)
CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', REDIS_URL)

# Parallel Processing Settings
# Use gevent pool for concurrent processing on Windows (alternative to prefork)
# This allows multiple videos to process simultaneously
CELERY_WORKER_POOL = 'threads'  # Use threading pool (works on Windows)
CELERY_WORKER_CONCURRENCY = 4  # Process up to 4 videos at once (matches your 4 channels!)
CELERY_WORKER_PREFETCH_MULTIPLIER = 1  # Take 1 task at a time per worker
CELERY_TASK_ACKS_LATE = True  # Only acknowledge task after completion (safer)

# File upload limits (in bytes)
MAX_UPLOAD_SIZE = int(os.environ.get('MAX_UPLOAD_SIZE', 500 * 1024 * 1024))  # 500MB default

# Traffic Management Settings
RAIPUR_COORDINATES = {
    'lat': float(os.environ.get('RAIPUR_DEFAULT_LAT', 21.2514)),
    'lng': float(os.environ.get('RAIPUR_DEFAULT_LNG', 81.6091)),
    'zoom': int(os.environ.get('RAIPUR_DEFAULT_ZOOM', 12))
}

TRAFFIC_SIGNAL_DEFAULTS = {
    'green_time_ns': int(os.environ.get('DEFAULT_GREEN_TIME_NS', 35)),
    'green_time_ew': int(os.environ.get('DEFAULT_GREEN_TIME_EW', 30)),
    'yellow_time': int(os.environ.get('DEFAULT_YELLOW_TIME', 3)),
    'all_red_time': int(os.environ.get('DEFAULT_ALL_RED_TIME', 2))
}

CONGESTION_THRESHOLDS = {
    'low': int(os.environ.get('CONGESTION_LOW_THRESHOLD', 5)),
    'medium': int(os.environ.get('CONGESTION_MEDIUM_THRESHOLD', 15)),
    'high': int(os.environ.get('CONGESTION_HIGH_THRESHOLD', 25))
}

# Supabase Configuration (if using)
SUPABASE_URL = os.environ.get('SUPABASE_URL', '')
SUPABASE_KEY = os.environ.get('SUPABASE_KEY', '')
SUPABASE_SERVICE_KEY = os.environ.get('SUPABASE_SERVICE_KEY', '')
