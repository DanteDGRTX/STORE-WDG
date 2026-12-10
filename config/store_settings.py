import os
from pathlib import Path
from datetime import timedelta
BASE_DIR=Path(__file__).resolve().parent.parent
DEBUG=os.environ.get('STORE_DEBUG','1')=='1'
DATA_DIR=Path(os.environ.get('STORE_DATA_DIR',str(BASE_DIR/'data')))
DATA_DIR.mkdir(parents=True,exist_ok=True)
SECRET_KEY=os.environ.get('STORE_SECRET_KEY','')
if not SECRET_KEY:
    if not DEBUG: raise RuntimeError('STORE_SECRET_KEY obligatorio en produccion')
    p=DATA_DIR/'dev-secret'
    if not p.exists():
        import secrets
        p.write_text(secrets.token_urlsafe(64))
    SECRET_KEY=p.read_text().strip()
ALLOWED_HOSTS=os.environ.get('STORE_ALLOWED_HOSTS','localhost,127.0.0.1,testserver').split(',')
CSRF_TRUSTED_ORIGINS=[x for x in os.environ.get('STORE_CSRF_ORIGINS','').split(',') if x]
INSTALLED_APPS=['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','shop','axes']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','whitenoise.middleware.WhiteNoiseMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware','shop.security.SecurityHeadersMiddleware','shop.security.AdminOTPGuardMiddleware','axes.middleware.AxesMiddleware']
ROOT_URLCONF='config.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages','shop.context.store_context']}}]
WSGI_APPLICATION='config.wsgi.application'
if os.environ.get('STORE_DB_NAME'):
    DATABASES={'default':{'ENGINE':'django.db.backends.postgresql','NAME':os.environ['STORE_DB_NAME'],'USER':os.environ['STORE_DB_USER'],'PASSWORD':os.environ['STORE_DB_PASSWORD'],'HOST':os.environ.get('STORE_DB_HOST','127.0.0.1'),'PORT':os.environ.get('STORE_DB_PORT','5544'),'CONN_MAX_AGE':60,'OPTIONS':{'connect_timeout':10}}}
else: DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':DATA_DIR/'store.sqlite3','OPTIONS':{'timeout':20}}}
AUTH_USER_MODEL='shop.User'
AUTHENTICATION_BACKENDS=['axes.backends.AxesStandaloneBackend','django.contrib.auth.backends.ModelBackend']
PASSWORD_HASHERS=['django.contrib.auth.hashers.Argon2PasswordHasher','django.contrib.auth.hashers.PBKDF2PasswordHasher']
AUTH_PASSWORD_VALIDATORS=[{'NAME':'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},{'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator','OPTIONS':{'min_length':12}},{'NAME':'django.contrib.auth.password_validation.CommonPasswordValidator'},{'NAME':'django.contrib.auth.password_validation.NumericPasswordValidator'}]
AXES_FAILURE_LIMIT=5
AXES_COOLOFF_TIME=timedelta(minutes=15)
AXES_RESET_ON_SUCCESS=True
AXES_LOCKOUT_PARAMETERS=['ip_address']
AXES_CLIENT_IP_CALLABLE='shop.security.client_ip'
AXES_LOCKOUT_TEMPLATE='shop/locked.html'
LANGUAGE_CODE='es-pe'
TIME_ZONE='America/Lima'
USE_I18N=True
USE_TZ=True
STATIC_URL='/static/'
STATIC_ROOT=BASE_DIR/'staticfiles'
STATICFILES_DIRS=[BASE_DIR/'static']
MEDIA_URL='/media/'
MEDIA_ROOT=Path(os.environ.get('STORE_MEDIA_DIR',str(DATA_DIR/'media')))
FILE_UPLOAD_DIRECTORY_PERMISSIONS=0o755
FILE_UPLOAD_PERMISSIONS=0o644
STORAGES={'default':{'BACKEND':'django.core.files.storage.FileSystemStorage'},'staticfiles':{'BACKEND':'whitenoise.storage.CompressedManifestStaticFilesStorage' if not DEBUG else 'django.contrib.staticfiles.storage.StaticFilesStorage'}}
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
LOGIN_URL='/cuenta/ingresar/'
LOGIN_REDIRECT_URL='/cuenta/'
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE='Lax'
SESSION_COOKIE_AGE=43200
SESSION_COOKIE_SECURE=not DEBUG
CSRF_COOKIE_SECURE=not DEBUG
SECURE_SSL_REDIRECT=not DEBUG
SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
SECURE_HSTS_SECONDS=31536000 if not DEBUG else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
SECURE_CONTENT_TYPE_NOSNIFF=True
SECURE_REFERRER_POLICY='same-origin'
X_FRAME_OPTIONS='DENY'
DATA_UPLOAD_MAX_MEMORY_SIZE=2*1024*1024
FILE_UPLOAD_MAX_MEMORY_SIZE=5*1024*1024
EMAIL_BACKEND=os.environ.get('STORE_EMAIL_BACKEND','django.core.mail.backends.console.EmailBackend')
EMAIL_HOST=os.environ.get('STORE_EMAIL_HOST','')
EMAIL_PORT=int(os.environ.get('STORE_EMAIL_PORT','587'))
EMAIL_USE_TLS=True
EMAIL_HOST_USER=os.environ.get('STORE_EMAIL_USER','')
EMAIL_HOST_PASSWORD=os.environ.get('STORE_EMAIL_PASSWORD','')
DEFAULT_FROM_EMAIL=os.environ.get('STORE_FROM_EMAIL','no-reply@example.invalid')
STORE_DOMAIN=os.environ.get('STORE_DOMAIN','zapatillaswillyamstorel.com')
PAYMENTS_SIMULATED=True
