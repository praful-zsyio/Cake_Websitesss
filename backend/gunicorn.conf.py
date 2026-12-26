"""Gunicorn configuration for Crumb Room Django WSGI backend."""
import multiprocessing
import os

port = os.environ.get('PORT', '8000')
bind = os.environ.get('GUNICORN_BIND', f'0.0.0.0:{port}')
workers = int(os.environ.get('GUNICORN_WORKERS', max(2, min(4, multiprocessing.cpu_count() * 2 + 1))))
threads = int(os.environ.get('GUNICORN_THREADS', 2))
worker_class = 'gthread'
timeout = int(os.environ.get('GUNICORN_TIMEOUT', 60))
graceful_timeout = 30
keepalive = 5
accesslog = '-'
errorlog = '-'
loglevel = os.environ.get('GUNICORN_LOG_LEVEL', 'info')
