from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.signals import user_login_failed, user_logged_in
from django.core.cache import cache

from .models import UserProfile, AdvancedSettings


User = get_user_model()


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance, voornaam=instance.first_name or '', achternaam=instance.last_name or '', telefoon='')
        # Automatische groepsindeling
        try:
            users_group, _ = Group.objects.get_or_create(name='Gebruikers')
            admins_group, _ = Group.objects.get_or_create(name='Beheerders')
            if instance.is_staff or instance.is_superuser:
                instance.groups.add(admins_group)
            else:
                instance.groups.add(users_group)
        except Exception:
            # Groepen bestaan mogelijk nog niet tijdens migraties
            pass


def _bf_keys(request, credentials):
    try:
        adv = AdvancedSettings.get_solo()
    except Exception:
        adv = None
    scope = getattr(adv, 'brute_force_scope', 'ip_or_account') if adv else 'ip_or_account'
    ip = ''
    if request is not None:
        ip = request.META.get('REMOTE_ADDR', '')
    user_key = (credentials or {}).get('username') or (credentials or {}).get('email') or ''
    keys = []
    if scope in ('ip', 'ip_or_account') and ip:
        keys.append(('ip', ip))
    if scope in ('account', 'ip_or_account') and user_key:
        keys.append(('user', user_key))
    return adv, keys


@receiver(user_login_failed)
def on_login_failed(sender, credentials, request, **kwargs):
    adv, keys = _bf_keys(request, credentials)
    if not adv or not getattr(adv, 'brute_force_enabled', True):
        return
    max_attempts = getattr(adv, 'brute_force_max_attempts', 5)
    lock_minutes = getattr(adv, 'brute_force_lock_minutes', 15)
    for kind, value in keys:
        count_key = f"bf_count:{kind}:{value}"
        count = cache.get(count_key, 0) + 1
        cache.set(count_key, count, lock_minutes * 60)
        if count >= max_attempts:
            lock_key = f"bf_lock:{kind}:{value}"
            cache.set(lock_key, True, lock_minutes * 60)


@receiver(user_logged_in)
def on_login_success(sender, request, user, **kwargs):
    adv, keys = _bf_keys(request, {'username': getattr(user, 'email', '')})
    if not adv:
        return
    for kind, value in keys:
        cache.delete(f"bf_count:{kind}:{value}")
