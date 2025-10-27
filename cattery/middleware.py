from __future__ import annotations

from django.conf import settings
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.utils.deprecation import MiddlewareMixin
from django.core.cache import cache
from django.utils import timezone
from django.http import JsonResponse
import requests


class MaintenanceModeMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Skip for static and media
        path = request.path
        if settings.STATIC_URL and path.startswith(settings.STATIC_URL):
            return None
        if settings.MEDIA_URL and path.startswith(settings.MEDIA_URL):
            return None

        # Ensure auth middleware ran so request.user exists
        user = getattr(request, 'user', None)

        try:
            from .models import SiteSettings
            config = SiteSettings.get_solo()
        except Exception:
            # If DB not migrated yet, do nothing
            return None

        if not getattr(config, 'maintenance_mode', False):
            return None

        # Allow admin site and staff users
        if user and user.is_authenticated and (user.is_staff or user.is_superuser):
            return None
        if getattr(config, 'allow_admin_access', True) and path.startswith('/admin/'):
            return None
        # Allow login routes so staff can sign in
        if path.startswith('/accounts/login') or path.startswith('/accounts/logout') or path.startswith('/accounts/password'):
            return None

        html = render_to_string('maintenance.html', {
            'title': getattr(config, 'maintenance_title', 'Onderhoud'),
            'message': getattr(config, 'maintenance_message', ''),
        })
        resp = HttpResponse(html, status=503)
        resp['Retry-After'] = '3600'
        return resp


class BruteForceProtectionMiddleware(MiddlewareMixin):
    login_paths = {'/accounts/login/', '/accounts/signup/'}

    def process_request(self, request):
        from .models import AdvancedSettings
        try:
            settings = AdvancedSettings.get_solo()
        except Exception:
            return None
        if not getattr(settings, 'brute_force_enabled', True):
            return None
        if request.path not in self.login_paths:
            return None

        ip = self._client_ip(request)
        user_key = request.POST.get('login') or request.POST.get('email') or ''
        scope = settings.brute_force_scope
        if scope in ('ip', 'ip_or_account'):
            if cache.get(self._lock_key('ip', ip)):
                return self._locked_response(settings)
        if scope in ('account', 'ip_or_account') and user_key:
            if cache.get(self._lock_key('user', user_key)):
                return self._locked_response(settings)
        return None

    def _client_ip(self, request):
        return request.META.get('REMOTE_ADDR', '')

    def _lock_key(self, kind, value):
        return f"bf_lock:{kind}:{value}"

    def _locked_response(self, settings):
        minutes = settings.brute_force_lock_minutes
        html = render_to_string('security/locked.html', {'minutes': minutes})
        return HttpResponse(html, status=429)


class CaptchaMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Only enforce on auth endpoints when enabled
        if request.method != 'POST':
            return None
        if request.path not in {'/accounts/login/', '/accounts/signup/'}:
            return None
        from .models import AdvancedSettings
        try:
            adv = AdvancedSettings.get_solo()
        except Exception:
            return None
        if not getattr(adv, 'captcha_enabled', False):
            return None
        token = request.POST.get('g-recaptcha-response')
        if not token:
            return HttpResponse('Captcha verificatie vereist.', status=400)
        # Verify with Google
        try:
            r = requests.post('https://www.google.com/recaptcha/api/siteverify', data={
                'secret': adv.captcha_secret_key,
                'response': token,
                'remoteip': request.META.get('REMOTE_ADDR')
            }, timeout=3)
            data = r.json()
            if not data.get('success'):
                return HttpResponse('Captcha verificatie mislukt.', status=400)
        except Exception:
            # Fail closed to be safe
            return HttpResponse('Captcha verificatie niet beschikbaar.', status=400)
        return None
