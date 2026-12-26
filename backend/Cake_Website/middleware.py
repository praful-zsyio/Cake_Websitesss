"""
Production middleware:
- RequestIDMiddleware: attaches X-Request-ID for distributed tracing across load-balanced nodes
- RateLimitMiddleware: sliding-window rate limiting backed by Redis (via Django cache)
- SecurityHeadersMiddleware: adds defensive HTTP security headers
"""
import time
import uuid

from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse


class RequestIDMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        req_id = request.META.get('HTTP_X_REQUEST_ID') or uuid.uuid4().hex
        request.request_id = req_id
        response = self.get_response(request)
        response['X-Request-ID'] = req_id
        return response


class RateLimitMiddleware:
    """
    Cache-backed fixed/sliding window rate limiter for /api/ routes.
    Uses Redis when REDIS_URL is configured; gracefully falls back to LocMemCache in dev.
    """
    def __init__(self, get_response):
        self.get_response = get_response
        self.default_limit = getattr(settings, 'API_RATE_LIMIT', 120)
        self.auth_limit = getattr(settings, 'AUTH_RATE_LIMIT', 25)
        self.window = getattr(settings, 'RATE_LIMIT_WINDOW_SECONDS', 60)

    def _client_ip(self, request):
        xff = request.META.get('HTTP_X_FORWARDED_FOR')
        if xff:
            return xff.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '0.0.0.0')

    def __call__(self, request):
        path = request.path
        if not path.startswith('/api/'):
            return self.get_response(request)

        is_auth = path.startswith('/api/auth/')
        limit = self.auth_limit if is_auth else self.default_limit
        bucket = int(time.time() // self.window)
        ip = self._client_ip(request)
        scope = 'auth' if is_auth else 'api'
        key = f'rl:{scope}:{ip}:{bucket}'

        try:
            current = cache.get(key)
            if current is None:
                cache.set(key, 1, timeout=self.window + 5)
                current = 1
            else:
                current = int(current) + 1
                cache.set(key, current, timeout=self.window + 5)
        except Exception:
            # Never take down traffic if Redis is temporarily unavailable.
            current = 1

        remaining = max(0, limit - current)
        retry_after = self.window - (int(time.time()) % self.window)

        if current > limit:
            resp = JsonResponse({
                'error': 'Rate limit exceeded. Please retry shortly.',
                'limit': limit,
                'window_seconds': self.window,
                'retry_after': retry_after,
            }, status=429)
            resp['Retry-After'] = str(retry_after)
            resp['X-RateLimit-Limit'] = str(limit)
            resp['X-RateLimit-Remaining'] = '0'
            return resp

        response = self.get_response(request)
        response['X-RateLimit-Limit'] = str(limit)
        response['X-RateLimit-Remaining'] = str(remaining)
        return response


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault('X-Content-Type-Options', 'nosniff')
        response.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        response.setdefault('Permissions-Policy', 'geolocation=(), microphone=(), camera=()')
        return response
