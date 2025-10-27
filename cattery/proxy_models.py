from __future__ import annotations

from .models import AdvancedSettings, DesignSettings, SiteSettings
from django.contrib.sites.models import Site
from django.contrib.auth.models import User
from allauth.account.models import EmailAddress


class AdvancedSettingsProxy(AdvancedSettings):
    class Meta:
        proxy = True
        app_label = 'geavanceerd'
        verbose_name = 'Geavanceerde instellingen'
        verbose_name_plural = 'Geavanceerde instellingen'


class DesignSettingsProxy(DesignSettings):
    class Meta:
        proxy = True
        app_label = 'geavanceerd'
        verbose_name = 'Ontwerp-instellingen'
        verbose_name_plural = 'Ontwerp-instellingen'


class SiteSettingsProxy(SiteSettings):
    class Meta:
        proxy = True
        app_label = 'geavanceerd'
        verbose_name = 'Site-instellingen'
        verbose_name_plural = 'Site-instellingen'


class SiteProxy(Site):
    class Meta:
        proxy = True
        app_label = 'geavanceerd'
        verbose_name = 'Websites'
        verbose_name_plural = 'Websites'


class UserProxy(User):
    class Meta:
        proxy = True
        app_label = 'accounts_admin'
        verbose_name = 'Gebruiker'
        verbose_name_plural = 'Gebruikers'


class EmailAddressProxy(EmailAddress):
    class Meta:
        proxy = True
        app_label = 'accounts_admin'
        verbose_name = 'E‑mailadressen'
        verbose_name_plural = 'E‑mailadressen'
