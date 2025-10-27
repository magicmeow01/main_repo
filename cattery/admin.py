from django.contrib import admin, messages
from django import forms
from django.shortcuts import render
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.conf import settings
from django.template import Template, Context

from .models import UserProfile, Cat, CatSubscription, CatAssignment, HomePage, CatPhoto, SiteSettings, DesignSettings
from .proxy_models import AdvancedSettingsProxy, DesignSettingsProxy, SiteSettingsProxy, SiteProxy, UserProxy, EmailAddressProxy
from django.contrib.sites.models import Site
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount, SocialApp, SocialToken
from django.urls import path
from django.shortcuts import redirect


class UserProfileAdminForm(forms.ModelForm):
    email_verified = forms.BooleanField(
        label='E-mail geverifieerd', required=False,
        help_text='Markeer het primaire e-mailadres van deze gebruiker als geverifieerd.'
    )

    class Meta:
        model = UserProfile
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.instance.user if self.instance and self.instance.pk else None
        is_verified = False
        if user and user.email:
            is_verified = EmailAddress.objects.filter(user=user, email=user.email, verified=True).exists()
        elif user:
            is_verified = EmailAddress.objects.filter(user=user, verified=True).exists()
        self.fields['email_verified'].initial = is_verified


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    form = UserProfileAdminForm
    list_display = ('user', 'voornaam', 'achternaam', 'telefoon', 'woonplaats', 'email_verified_flag', 'created_at')
    search_fields = ('voornaam', 'achternaam', 'user__email', 'woonplaats')

    def email_verified_flag(self, obj):
        user = obj.user
        return EmailAddress.objects.filter(user=user, email=user.email or '', verified=True).exists() or \
               EmailAddress.objects.filter(user=user, verified=True).exists()
    email_verified_flag.short_description = 'E-mail geverifieerd'
    email_verified_flag.boolean = True

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # Reflect checkbox into allauth EmailAddress
        if 'email_verified' in form.cleaned_data:
            desired = bool(form.cleaned_data['email_verified'])
            user = obj.user
            if not user.email:
                self.message_user(request, 'Gebruiker heeft geen e-mailadres; kan verificatie niet instellen.', level=messages.WARNING)
                return
            email_addr, created = EmailAddress.objects.get_or_create(user=user, email=user.email, defaults={'primary': True})
            if desired and not email_addr.verified:
                email_addr.verified = True
                email_addr.primary = True
                email_addr.save(update_fields=['verified', 'primary'])
                self.message_user(request, f'E-mailadres {user.email} gemarkeerd als geverifieerd.', level=messages.SUCCESS)
            elif not desired and email_addr.verified:
                email_addr.verified = False
                email_addr.save(update_fields=['verified'])
                self.message_user(request, f'E-mailadres {user.email} is niet langer geverifieerd.', level=messages.INFO)


def _render_assignment_email(context):
    # Load admin-configurable template if present; fallback to file template
    try:
        from .models import AdvancedSettings
        adv = AdvancedSettings.get_solo()
        subject_tpl = adv.assignment_email_subject or 'Je bent geselecteerd voor {{ cat.naam }}'
        if adv.assignment_email_html:
            html = Template(adv.assignment_email_html).render(Context(context))
        else:
            html = render_to_string('email/assignment_selected.html', context)
        subject = Template(subject_tpl).render(Context(context)).strip()
        return subject, html
    except Exception:
        subject = f"Je bent geselecteerd voor {context['cat'].naam}"
        html = render_to_string('email/assignment_selected.html', context)
        return subject, html


def assign_cat_action(modeladmin, request, queryset):
    if queryset.count() != 1:
        modeladmin.message_user(request, 'Selecteer precies één kat voor toewijzing.', level=messages.ERROR)
        return
    cat = queryset.first()
    subscribers = CatSubscription.objects.filter(cat=cat).select_related('user')
    if request.method == 'POST' and 'user_id' in request.POST:
        try:
            user_id = int(request.POST.get('user_id'))
        except (TypeError, ValueError):
            modeladmin.message_user(request, 'Ongeldige gebruiker geselecteerd.', level=messages.ERROR)
            return

        selected = None
        for s in subscribers:
            if s.user_id == user_id:
                selected = s.user
                break
        if not selected:
            modeladmin.message_user(request, 'Gebruiker niet gevonden bij inschrijvingen.', level=messages.ERROR)
            return

        CatAssignment.objects.create(cat=cat, user=selected, assigned_by=request.user)
        cat.status = Cat.Status.ASSIGNED
        cat.save(update_fields=['status'])

        # Verstuur e-mail
        profile = getattr(selected, 'profile', None)
        context = {
            'user': selected,
            'profile': profile,
            'cat': cat,
        }
        subject, html = _render_assignment_email(context)
        send_mail(
            subject=subject,
            message='Je bent geselecteerd.',
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
            recipient_list=[selected.email],
            html_message=html,
            fail_silently=True,
        )

        modeladmin.message_user(request, f'{cat.naam} is toegewezen en e-mail is verstuurd.', level=messages.SUCCESS)
        return

    context = {
        'title': f'Wijs kat toe: {cat.naam}',
        'cat': cat,
        'subscribers': subscribers,
    }
    return render(request, 'admin/assign_cat.html', context)


class CatPhotoInline(admin.TabularInline):
    model = CatPhoto
    extra = 1
    fields = ('image', 'caption')


@admin.register(Cat)
class CatAdmin(admin.ModelAdmin):
    list_display = ('naam', 'ras', 'geslacht', 'status', 'created_at', 'aantal_inschrijvingen', 'eerste_inschrijving')
    list_filter = ('status', 'geslacht', 'ras')
    search_fields = ('naam', 'ras')
    actions = [assign_cat_action]
    inlines = [CatPhotoInline]

    def get_inlines(self, request, obj=None):
        # Add a readonly inline to show assignments history
        class CatAssignmentInline(admin.TabularInline):
            model = CatAssignment
            extra = 0
            fields = ('user', 'assigned_by', 'assigned_at')
            readonly_fields = ('user', 'assigned_by', 'assigned_at')
            can_delete = False

        return [CatPhotoInline, CatAssignmentInline]

    def aantal_inschrijvingen(self, obj):
        return obj.subscriptions.count()
    aantal_inschrijvingen.short_description = 'Inschrijvingen'

    def eerste_inschrijving(self, obj):
        first = obj.subscriptions.order_by('created_at').first()
        if not first:
            return '-'
        user = first.user
        return f"{getattr(user,'email','')} op {first.created_at:%Y-%m-%d %H:%M}"
    eerste_inschrijving.short_description = 'Eerste inschrijving'


@admin.register(CatSubscription)
class CatSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'cat', 'created_at')
    list_filter = ('created_at', 'cat')
    search_fields = ('user__email', 'cat__naam')
    actions = ['assign_to_user']

    def assign_to_user(self, request, queryset):
        assigned = 0
        skipped = 0
        for sub in queryset.select_related('cat', 'user'):
            cat = sub.cat
            user = sub.user
            if cat.status == Cat.Status.ASSIGNED:
                skipped += 1
                continue
            # create assignment
            CatAssignment.objects.create(cat=cat, user=user, assigned_by=request.user)
            cat.status = Cat.Status.ASSIGNED
            cat.save(update_fields=['status'])

            # Send email
            profile = getattr(user, 'profile', None)
            context = {'user': user, 'profile': profile, 'cat': cat}
            subject, html = _render_assignment_email(context)
            send_mail(
                subject=subject,
                message='Je bent geselecteerd.',
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
                recipient_list=[user.email],
                html_message=html,
                fail_silently=True,
            )
            assigned += 1
        if assigned:
            self.message_user(request, f'{assigned} inschrijving(en) toegewezen.', level=messages.SUCCESS)
        if skipped:
            self.message_user(request, f'{skipped} overgeslagen (kat al gereserveerd).', level=messages.WARNING)
    assign_to_user.short_description = 'Wijs geselecteerde inschrijvingen toe aan gebruikers'


@admin.register(CatAssignment)
class CatAssignmentAdmin(admin.ModelAdmin):
    list_display = ('cat', 'user', 'assigned_by', 'assigned_at')
    list_filter = ('assigned_at',)
    search_fields = ('cat__naam', 'user__email')


@admin.register(HomePage)
class HomePageAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Pagina', {
            'fields': ('page_title',),
        }),
        ('Hero', {
            'fields': ('hero_title', 'hero_subtitle', 'hero_image'),
        }),
        ('Features', {
            'fields': (
                ('feature1_icon', 'feature1_title', 'feature1_text'),
                ('feature2_icon', 'feature2_title', 'feature2_text'),
                ('feature3_icon', 'feature3_title', 'feature3_text'),
            )
        }),
        ('Over ons', {
            'fields': ('about_title', 'about_text', 'about_image'),
        }),
        ('Overig', {
            'fields': ('selection_title',),
        }),
    )

    def has_add_permission(self, request):
        # Sta slechts één record toe (singleton)
        if HomePage.objects.exists():
            return False
        return super().has_add_permission(request)

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path('<path:object_id>/reset-sizes/', self.admin_site.admin_view(self.reset_sizes), name='cattery_homepage_reset_sizes'),
        ]
        return custom + urls

    def reset_sizes(self, request, object_id):
        obj = HomePage.objects.get(pk=object_id)
        # Reset to model defaults
        obj.hero_min_height = HomePage._meta.get_field('hero_min_height').default
        obj.features_padding_y = HomePage._meta.get_field('features_padding_y').default
        obj.about_min_height = HomePage._meta.get_field('about_min_height').default
        obj.about_image_offset = 0
        obj.about_text_offset = 0
        obj.save(update_fields=['hero_min_height', 'features_padding_y', 'about_min_height', 'about_image_offset', 'about_text_offset'])
        self.message_user(request, 'Sectiegroottes hersteld naar standaardwaarden.', level=messages.SUCCESS)
        return redirect('admin:cattery_homepage_change', object_id)

# Admin site branding
admin.site.site_header = 'Beheer'
admin.site.index_title = 'Beheer'
admin.site.site_title = 'Magic Meow Beheer'


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('maintenance_mode', 'allow_admin_access', 'updated_at')

    def has_add_permission(self, request):
        if SiteSettings.objects.exists():
            return False
        return super().has_add_permission(request)

# Verberg allauth SocialAccount modellen uit het admin-overzicht
for mdl in (SocialAccount, SocialApp, SocialToken):
    try:
        admin.site.unregister(mdl)
    except admin.sites.NotRegistered:
        pass

# Verplaats Gebruikers en E-mailadressen onder 'Accounts'
User = get_user_model()
try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass
try:
    admin.site.unregister(EmailAddress)
except admin.sites.NotRegistered:
    pass

admin.site.register(UserProxy, DjangoUserAdmin)

@admin.register(EmailAddressProxy)
class EmailAddressProxyAdmin(admin.ModelAdmin):
    list_display = ('email', 'user', 'verified', 'primary')
    list_filter = ('verified', 'primary')
    search_fields = ('email', 'user__email')


@admin.register(DesignSettings)
class DesignSettingsAdmin(admin.ModelAdmin):
    class DesignSettingsAdminForm(forms.ModelForm):
        # Teksten (van HomePage) — bewerkbaar via Ontwerp-instellingen
        hero_title = forms.CharField(label='Hero titel', required=False)
        hero_subtitle = forms.CharField(label='Hero subtitel', required=False)

        feature1_icon = forms.CharField(label='Feature 1 icoon', required=False)
        feature1_title = forms.CharField(label='Feature 1 titel', required=False)
        feature1_text = forms.CharField(label='Feature 1 tekst', required=False)

        feature2_icon = forms.CharField(label='Feature 2 icoon', required=False)
        feature2_title = forms.CharField(label='Feature 2 titel', required=False)
        feature2_text = forms.CharField(label='Feature 2 tekst', required=False)

        feature3_icon = forms.CharField(label='Feature 3 icoon', required=False)
        feature3_title = forms.CharField(label='Feature 3 titel', required=False)
        feature3_text = forms.CharField(label='Feature 3 tekst', required=False)

        about_title = forms.CharField(label='Over ons titel', required=False)
        about_text = forms.CharField(label='Over ons tekst', required=False, widget=forms.Textarea(attrs={'rows': 4}))
        selection_title = forms.CharField(label='Selectie panel titel', required=False)

        # HomePage vormgeving — verplaatst naar Ontwerp-instellingen
        hero_min_height = forms.IntegerField(label='Hero minimale hoogte (px)', required=False)
        features_padding_y = forms.IntegerField(label='Kenmerken sectie verticale padding (px)', required=False)
        about_min_height = forms.IntegerField(label='Over ons minimale hoogte (px)', required=False)
        about_image_offset = forms.IntegerField(label='Over ons afbeelding offset (%)', required=False)
        about_text_offset = forms.IntegerField(label='Over ons tekst offset (%)', required=False)
        full_width = forms.BooleanField(label='Volledige paginabreedte gebruiken', required=False)
        carousel_limit = forms.IntegerField(label='Aantal katten in carrousel', required=False)
        extra_threshold = forms.IntegerField(label='Drempel voor extra grid', required=False)

        class Meta:
            model = DesignSettings
            fields = '__all__'

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            try:
                hp = HomePage.get_solo()
                self.fields['hero_title'].initial = hp.hero_title
                self.fields['hero_subtitle'].initial = hp.hero_subtitle
                self.fields['feature1_icon'].initial = hp.feature1_icon
                self.fields['feature1_title'].initial = hp.feature1_title
                self.fields['feature1_text'].initial = hp.feature1_text
                self.fields['feature2_icon'].initial = hp.feature2_icon
                self.fields['feature2_title'].initial = hp.feature2_title
                self.fields['feature2_text'].initial = hp.feature2_text
                self.fields['feature3_icon'].initial = hp.feature3_icon
                self.fields['feature3_title'].initial = hp.feature3_title
                self.fields['feature3_text'].initial = hp.feature3_text
                self.fields['about_title'].initial = hp.about_title
                self.fields['about_text'].initial = hp.about_text
                self.fields['selection_title'].initial = hp.selection_title
                # HomePage vormgeving
                self.fields['hero_min_height'].initial = getattr(hp, 'hero_min_height', None)
                self.fields['features_padding_y'].initial = getattr(hp, 'features_padding_y', None)
                self.fields['about_min_height'].initial = getattr(hp, 'about_min_height', None)
                self.fields['about_image_offset'].initial = getattr(hp, 'about_image_offset', None)
                self.fields['about_text_offset'].initial = getattr(hp, 'about_text_offset', None)
                self.fields['full_width'].initial = getattr(hp, 'full_width', False)
                self.fields['carousel_limit'].initial = getattr(hp, 'carousel_limit', 4)
                self.fields['extra_threshold'].initial = getattr(hp, 'extra_threshold', 6)
            except Exception:
                pass

    fieldsets = (
        ('Teksten', {
            'fields': (
                ('hero_title', 'hero_subtitle'),
                ('feature1_icon', 'feature1_title', 'feature1_text'),
                ('feature2_icon', 'feature2_title', 'feature2_text'),
                ('feature3_icon', 'feature3_title', 'feature3_text'),
                'about_title', 'about_text', 'selection_title',
            ),
            'description': 'Frontend-teksten van de startpagina (hero, kenmerken, over ons, selectie)'
        }),
        ('Kleuren (globaal)', {
            'fields': ('accent', 'accent_light', 'accent_mid'),
            'description': 'Accentkleuren voor achtergronden en badges.'
        }),
        ('Kleuren per sectie', {
            'fields': (
                ('hero_from_color', 'hero_to_color'),
                'features_mid_color',
                'about_mid_color',
            ),
            'description': 'Specifieke achtergrondkleuren per sectie (hex).' 
        }),
        ('Secties', {
            'fields': ('section_order', 'show_hero', 'show_features', 'show_cats', 'show_overig', 'show_about'),
            'description': 'Zichtbaarheid en volgorde van secties op de homepage.'
        }),
        ('Formaat', {
            'fields': (
                'global_max_width',
                ('hero_width_percent', 'features_width_percent'),
                ('cats_width_percent', 'overig_width_percent', 'about_width_percent'),
                ('hero_height_px', 'features_height_px', 'about_height_px'),
            ),
            'description': 'Globale sitebreedte, sectie-breedtes (%) en optionele hoogtes (px).'
        }),
        ('Vormgeving (Homepagina)', {
            'fields': (
                ('hero_min_height', 'about_min_height'),
                'features_padding_y',
                ('about_image_offset', 'about_text_offset'),
                ('full_width', 'carousel_limit', 'extra_threshold'),
            ),
            'description': 'Homepage-specifieke vormgeving en gedrag, centraal beheerd.'
        }),
        ('Hero video', {
            'fields': (
                ('hero_video_enabled', 'hero_video_full_bleed'),
                'hero_video_static_path', 'hero_video_poster', 'hero_video_upload', 'hero_video_poster_upload',
                ('hero_video_autoplay', 'hero_video_muted', 'hero_video_loop', 'hero_video_playsinline', 'hero_video_controls'),
                ('hero_video_min_height_px', 'hero_video_height_vw', 'hero_video_max_height_px'),
                ('hero_video_object_fit', 'hero_video_object_position'),
                ('hero_ambient_enabled', 'hero_ambient_blur_px', 'hero_ambient_opacity_pct'),
                ('hero_ambient_width_pct', 'hero_ambient_height_pct'),
                ('hero_edge_fade_enabled', 'hero_edge_fade_top_px', 'hero_edge_fade_bottom_px'),
                ('hero_white_fade_enabled', 'hero_white_fade_top_px', 'hero_white_fade_bottom_px'),
                'hero_header_overlap_px',
            ),
            'description': 'Instellingen voor de videobanner (bron, autoplay/mute, formaat, achtergrondgloed en randvervaging).'
        })
    )

    form = DesignSettingsAdminForm

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # Schrijf tekst- en homepage-vormgevingsvelden naar HomePage singleton
        try:
            hp = HomePage.get_solo()
            for fname in (
                'hero_title', 'hero_subtitle',
                'feature1_icon', 'feature1_title', 'feature1_text',
                'feature2_icon', 'feature2_title', 'feature2_text',
                'feature3_icon', 'feature3_title', 'feature3_text',
                'about_title', 'about_text', 'selection_title',
                # Vormgeving
                'hero_min_height', 'features_padding_y', 'about_min_height',
                'about_image_offset', 'about_text_offset', 'full_width', 'carousel_limit', 'extra_threshold',
            ):
                if fname in form.cleaned_data and form.cleaned_data[fname] is not None:
                    setattr(hp, fname, form.cleaned_data[fname])
            hp.save()
        except Exception:
            pass

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        from django import forms as djforms
        # Gebruik kleurkiezer
        color = djforms.TextInput(attrs={'type': 'color'})
        for f in ('accent', 'accent_light', 'accent_mid', 'hero_from_color', 'hero_to_color', 'features_mid_color', 'about_mid_color'):
            if f in form.base_fields:
                form.base_fields[f].widget = color
        # Slider widgets
        rng_width = djforms.NumberInput(attrs={'type': 'range', 'min': 40, 'max': 120, 'step': 1})
        for f in ('hero_width_percent', 'features_width_percent', 'cats_width_percent', 'overig_width_percent', 'about_width_percent'):
            if f in form.base_fields:
                form.base_fields[f].widget = rng_width
        form.base_fields['global_max_width'].widget = djforms.NumberInput(attrs={'type': 'range', 'min': 800, 'max': 1800, 'step': 10})
        rng_height = djforms.NumberInput(attrs={'type': 'range', 'min': 200, 'max': 1200, 'step': 10})
        for f in ('hero_height_px', 'features_height_px', 'about_height_px'):
            if f in form.base_fields:
                form.base_fields[f].widget = rng_height
        # HomePage vormgeving sliders
        if 'hero_min_height' in form.base_fields:
            form.base_fields['hero_min_height'].widget = rng_height
        if 'about_min_height' in form.base_fields:
            form.base_fields['about_min_height'].widget = rng_height
        if 'features_padding_y' in form.base_fields:
            form.base_fields['features_padding_y'].widget = djforms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 200, 'step': 2})
        for f in ('about_image_offset', 'about_text_offset'):
            if f in form.base_fields:
                form.base_fields[f].widget = djforms.NumberInput(attrs={'type': 'range', 'min': -50, 'max': 50, 'step': 1})
        if 'carousel_limit' in form.base_fields:
            form.base_fields['carousel_limit'].widget = djforms.NumberInput(attrs={'type': 'range', 'min': 1, 'max': 12, 'step': 1})
        if 'extra_threshold' in form.base_fields:
            form.base_fields['extra_threshold'].widget = djforms.NumberInput(attrs={'type': 'range', 'min': 2, 'max': 12, 'step': 1})
        # Hero video widgets
        # Paths/text
        if 'hero_video_static_path' in form.base_fields:
            form.base_fields['hero_video_static_path'].widget.attrs.setdefault('placeholder', 'videos/Front_Video_loop_01.mp4')
        if 'hero_video_poster' in form.base_fields:
            form.base_fields['hero_video_poster'].widget.attrs.setdefault('placeholder', 'images/poster.jpg')
        # Ranges for hero video
        rng_px_small = djforms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 120, 'step': 1})
        rng_px_med = djforms.NumberInput(attrs={'type': 'range', 'min': 80, 'max': 720, 'step': 5})
        rng_pct_100_200 = djforms.NumberInput(attrs={'type': 'range', 'min': 80, 'max': 200, 'step': 1})
        rng_pct = djforms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 100, 'step': 1})
        rng_vw = djforms.NumberInput(attrs={'type': 'range', 'min': 10, 'max': 50, 'step': 1})
        for f in ('hero_ambient_blur_px', 'hero_edge_fade_top_px', 'hero_edge_fade_bottom_px', 'hero_white_fade_top_px', 'hero_white_fade_bottom_px'):
            if f in form.base_fields:
                form.base_fields[f].widget = rng_px_small
        for f in ('hero_video_min_height_px', 'hero_video_max_height_px', 'hero_header_overlap_px'):
            if f in form.base_fields:
                form.base_fields[f].widget = rng_px_med
        for f in ('hero_ambient_width_pct', 'hero_ambient_height_pct'):
            if f in form.base_fields:
                form.base_fields[f].widget = rng_pct_100_200
        for f in ('hero_ambient_opacity_pct',):
            if f in form.base_fields:
                form.base_fields[f].widget = rng_pct
        if 'hero_video_height_vw' in form.base_fields:
            form.base_fields['hero_video_height_vw'].widget = rng_vw
        return form

    def has_add_permission(self, request):
        if DesignSettings.objects.exists():
            return False
        return super().has_add_permission(request)

    # Reset button
    from django.urls import path
    from django.shortcuts import redirect
    def get_urls(self):
        urls = super().get_urls()
        custom = [
            self.path('reset-defaults/<path:object_id>/', self.admin_site.admin_view(self.reset_defaults), name='cattery_designsettings_reset'),
        ]
        return custom + urls

    def path(self, route, view, name=None):
        from django.urls import path as dpath
        return dpath(route, view, name=name)

    def reset_defaults(self, request, object_id):
        obj = DesignSettings.objects.get(pk=object_id)
        # reset to model defaults
        defaults = {
            'accent': '#f59e0b',
            'accent_light': '#fff7ed',
            'accent_mid': '#fef3c7',
            'global_max_width': 1200,
            'hero_width_percent': 100,
            'features_width_percent': 100,
            'cats_width_percent': 100,
            'overig_width_percent': 100,
            'about_width_percent': 100,
            'hero_height_px': None,
            'features_height_px': None,
            'about_height_px': None,
            # Hero video defaults
            'hero_video_enabled': True,
            'hero_video_full_bleed': True,
            'hero_video_static_path': 'videos/Front_Video_loop_01.mp4',
            'hero_video_poster': '',
            'hero_video_autoplay': True,
            'hero_video_muted': True,
            'hero_video_loop': True,
            'hero_video_playsinline': True,
            'hero_video_controls': False,
            'hero_video_min_height_px': 180,
            'hero_video_height_vw': 28,
            'hero_video_max_height_px': 360,
            'hero_video_object_fit': 'cover',
            'hero_video_object_position': 'center',
            'hero_ambient_enabled': True,
            'hero_ambient_blur_px': 40,
            'hero_ambient_opacity_pct': 70,
            'hero_ambient_width_pct': 110,
            'hero_ambient_height_pct': 140,
            'hero_edge_fade_enabled': True,
            'hero_edge_fade_top_px': 24,
            'hero_edge_fade_bottom_px': 24,
            'hero_white_fade_enabled': True,
            'hero_white_fade_top_px': 48,
            'hero_white_fade_bottom_px': 48,
        }
        for k, v in defaults.items():
            setattr(obj, k, v)
        obj.save()
        self.message_user(request, 'Ontwerp-instellingen hersteld naar standaardwaarden.', level=messages.SUCCESS)
        return self.redirect_change(object_id)

    def redirect_change(self, object_id):
        from django.shortcuts import redirect as _redirect
        return _redirect('admin:cattery_designsettings_change', object_id)


@admin.register(AdvancedSettingsProxy)
class AdvancedSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Omgeving', {
            'fields': ('secret_key', 'debug', 'allowed_hosts', 'database_url'),
            'description': 'Waarschuwing: sommige wijzigingen vereisen een herstart (bijv. database, debug).'
        }),
        ('E-mail', {
            'fields': ('email_backend', 'default_from_email', 'email_host', 'email_port', 'email_host_user', 'email_host_password', 'email_use_tls', 'email_use_ssl'),
        }),
        ('E-mail sjablonen', {
            'fields': ('assignment_email_subject', 'assignment_email_html'),
            'description': 'Sjabloon voor toewijzingsmail. Variabelen: {{ user }}, {{ profile }}, {{ cat }}'
        }),
        ('Google inloggen', {
            'fields': ('google_enabled', 'google_client_id', 'google_client_secret'),
        }),
        ('Beveiliging', {
            'fields': (
                'captcha_enabled', 'captcha_site_key', 'captcha_secret_key',
                'brute_force_enabled', 'brute_force_scope', 'brute_force_max_attempts', 'brute_force_lock_minutes',
            ),
            'description': 'Onzichtbare reCAPTCHA en bescherming tegen brute-force inloggen.'
        }),
        ('Acties', {
            'fields': tuple(),
            'description': 'Gebruik de knoppen bovenaan om in .env te schrijven of runtime toe te passen.'
        }),
    )

    list_display = ('debug', 'email_backend', 'google_enabled', 'captcha_enabled', 'brute_force_enabled', 'updated_at')

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        from django import forms as djforms
        # Placeholders and tooltips for production guidance
        if 'allowed_hosts' in form.base_fields:
            form.base_fields['allowed_hosts'].widget = djforms.TextInput(attrs={'placeholder': 'bijv. localhost,127.0.0.1'})

        # Mark password field as password input
        if 'email_host_password' in form.base_fields:
            form.base_fields['email_host_password'].widget = djforms.PasswordInput(render_value=True)

        def add_tip(fname, text, placeholder=None):
            if fname not in form.base_fields:
                return
            w = form.base_fields[fname].widget
            attrs = w.attrs
            classes = attrs.get('class', '')
            attrs['class'] = (classes + ' with-tooltip pr-8').strip()
            # Use native browser tooltip to ensure it shows on inputs
            attrs['title'] = text
            # Keep data-tooltip for potential future enhanced tooltips
            attrs['data-tooltip'] = text
            if placeholder:
                attrs.setdefault('placeholder', placeholder)
            w.attrs = attrs

        add_tip('secret_key', 'Sterke, unieke geheime sleutel. Voor productie: lange willekeurige string (bv. 50+ tekens). Bewaar in .env, niet in code.')
        add_tip('debug', 'DEBUG uit (False) in productie. Laat dit alleen aan in ontwikkeling.')
        add_tip('allowed_hosts', 'Komma-gescheiden hostnamen die deze site mogen bedienen. Voor Linux VPS: domein.nl, www.domein.nl, server-IP indien nodig.')
        add_tip('database_url', 'DATABASE_URL voor PostgreSQL. Voorbeeld: postgres://user:pass@127.0.0.1:5432/magicmeow.')

        add_tip('email_backend', 'E-mail backend. In productie gebruik SMTP backend. In ontwikkeling kan console backend.')
        add_tip('default_from_email', 'Standaard afzender. Voor productie: noreply@domein.nl.')
        add_tip('email_host', 'SMTP host. Voorbeeld: smtp.sendgrid.net of mail.domein.nl.')
        add_tip('email_port', 'SMTP poort. 587 met TLS of 465 met SSL.')
        add_tip('email_host_user', 'SMTP gebruikersnaam. Bij API-based SMTP vaak "apikey" of volledige gebruikersnaam.')
        add_tip('email_host_password', 'SMTP wachtwoord of API key. Bewaar veilig in .env.')
        add_tip('email_use_tls', 'Gebruik TLS (meestal True op poort 587).')
        add_tip('email_use_ssl', 'Gebruik SSL (meestal True op poort 465). Zet slechts één van TLS/SSL aan.')

        add_tip('google_enabled', 'Schakel Google inloggen in. Vereist Google Client ID/Secret en geldige OAuth redirect-URL.')
        add_tip('google_client_id', 'Google OAuth Client ID. Te vinden in Google Cloud Console → Credentials.')
        add_tip('google_client_secret', 'Google OAuth Client Secret (vertrouwelijk).')

        add_tip('captcha_enabled', 'Activeer onzichtbare reCAPTCHA voor login/registratie. Beschermt tegen bots.')
        add_tip('captcha_site_key', 'reCAPTCHA Site key (client). Verkrijgbaar bij Google reCAPTCHA admin.')
        add_tip('captcha_secret_key', 'reCAPTCHA Secret key (server). Bewaar in .env.')

        add_tip('brute_force_enabled', 'Schakel bescherming tegen brute-force in. Blokkeert na X mislukte pogingen gedurende Y minuten.')
        add_tip('brute_force_scope', 'Kies of de blokkade geldt per IP, per account of beide (IP of account).')
        add_tip('brute_force_max_attempts', 'Aantal mislukte pogingen voor er een blokkade volgt. Voor productie: 5–10.')
        add_tip('brute_force_lock_minutes', 'Duur van de blokkade (minuten). Voor productie: 10–30, afhankelijk van beleid.')

        # Prefill default email template/subject when empty to show a sensible starting point
        # Subject
        if 'assignment_email_subject' in form.base_fields:
            if not (obj and getattr(obj, 'assignment_email_subject', '').strip()):
                form.base_fields['assignment_email_subject'].initial = 'Je bent geselecteerd voor {{ cat.naam }}'

        # HTML body
        if 'assignment_email_html' in form.base_fields:
            # Make sure we use a larger textarea
            form.base_fields['assignment_email_html'].widget = djforms.Textarea(attrs={'rows': 10})
            try:
                from django.conf import settings as djsettings
                default_path = (djsettings.BASE_DIR / 'templates' / 'email' / 'assignment_selected.html')
                if default_path.exists():
                    default_html = default_path.read_text(encoding='utf-8')
                    if not (obj and getattr(obj, 'assignment_email_html', '').strip()):
                        form.base_fields['assignment_email_html'].initial = default_html
            except Exception:
                # Fallback minimal template if file missing
                if not (obj and getattr(obj, 'assignment_email_html', '').strip()):
                    form.base_fields['assignment_email_html'].initial = (
                        "<!DOCTYPE html>\n<html lang=\"nl\">\n  <body>\n    <p>Gefeliciteerd {{ user.first_name|default:profile.voornaam }},</p>\n"
                        "    <p>Je bent geselecteerd voor de kat <strong>{{ cat.naam }}</strong>. "
                        "We nemen telefonisch contact met je op via <strong>{{ profile.telefoon }}</strong>.</p>\n"
                        "    <p>Met vriendelijke groet,<br>Magic Meow</p>\n  </body>\n</html>"
                    )
        return form

    class Media:
        css = {'all': ('admin/tooltips.css',)}

    def has_add_permission(self, request):
        # Use the proxy's manager to enforce singleton
        if self.model.objects.exists():
            return False
        return super().has_add_permission(request)

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            self.path('<path:object_id>/apply/', self.admin_site.admin_view(self.apply_now), name='geavanceerd_advancedsettingsproxy_apply'),
            self.path('<path:object_id>/export-env/', self.admin_site.admin_view(self.export_env), name='geavanceerd_advancedsettingsproxy_export_env'),
        ]
        return custom + urls

    def path(self, route, view, name=None):
        from django.urls import path as dpath
        return dpath(route, view, name=name)

    def apply_now(self, request, object_id):
        from .models import AdvancedSettings
        settings_obj = AdvancedSettings.objects.get(pk=object_id)
        from django.conf import settings as djsettings
        # Apply email settings at runtime
        if settings_obj.email_backend:
            djsettings.EMAIL_BACKEND = settings_obj.email_backend
        if settings_obj.default_from_email:
            djsettings.DEFAULT_FROM_EMAIL = settings_obj.default_from_email
        if settings_obj.email_host:
            djsettings.EMAIL_HOST = settings_obj.email_host
        djsettings.EMAIL_PORT = settings_obj.email_port
        djsettings.EMAIL_HOST_USER = settings_obj.email_host_user
        djsettings.EMAIL_HOST_PASSWORD = settings_obj.email_host_password
        djsettings.EMAIL_USE_TLS = settings_obj.email_use_tls
        djsettings.EMAIL_USE_SSL = settings_obj.email_use_ssl

        # Configure Google SocialApp
        try:
            from allauth.socialaccount.models import SocialApp
            from django.contrib.sites.models import Site
            site = Site.objects.get(pk=1)
            app, _ = SocialApp.objects.get_or_create(provider='google', defaults={'name': 'Google'})
            app.name = 'Google'
            app.client_id = settings_obj.google_client_id or ''
            app.secret = settings_obj.google_client_secret or ''
            app.save()
            app.sites.set([site])
        except Exception:
            pass

        self.message_user(request, 'Instellingen toegepast (runtime). Sommige wijzigingen vereisen herstart.', level=messages.SUCCESS)
        return self.redirect_change(object_id)

    def export_env(self, request, object_id):
        import os
        from django.conf import settings as djsettings
        base = djsettings.BASE_DIR
        path = os.path.join(base, '.env')
        from .models import AdvancedSettings
        s = AdvancedSettings.objects.get(pk=object_id)
        lines = [
            f'SECRET_KEY={s.secret_key or djsettings.SECRET_KEY}',
            f'DEBUG={str(s.debug)}',
            f'ALLOWED_HOSTS={s.allowed_hosts}',
            f'DATABASE_URL={s.database_url}',
            f'EMAIL_BACKEND={s.email_backend}',
            f'EMAIL_HOST={s.email_host}',
            f'EMAIL_PORT={s.email_port}',
            f'EMAIL_HOST_USER={s.email_host_user}',
            f'EMAIL_HOST_PASSWORD={s.email_host_password}',
            f'EMAIL_USE_TLS={str(s.email_use_tls)}',
            f'EMAIL_USE_SSL={str(s.email_use_ssl)}',
            f'DEFAULT_FROM_EMAIL={s.default_from_email}',
            f'GOOGLE_ENABLED={str(s.google_enabled)}',
            f'GOOGLE_CLIENT_ID={s.google_client_id}',
            f'GOOGLE_CLIENT_SECRET={s.google_client_secret}',
        ]
        with open(path, 'w') as f:
            f.write('\n'.join(lines) + '\n')
        self.message_user(request, f'.env geëxporteerd naar {path}', level=messages.SUCCESS)
        return self.redirect_change(object_id)

    def redirect_change(self, object_id):
        from django.shortcuts import redirect as _redirect
        return _redirect('admin:geavanceerd_advancedsettingsproxy_change', object_id)

# Re-register proxies under 'Geavanceerde instellingen' group and hide originals
try:
    admin.site.unregister(DesignSettings)
except admin.sites.NotRegistered:
    pass
try:
    admin.site.unregister(SiteSettings)
except admin.sites.NotRegistered:
    pass
try:
    admin.site.unregister(Site)
except admin.sites.NotRegistered:
    pass

admin.site.register(DesignSettingsProxy, DesignSettingsAdmin)
admin.site.register(SiteSettingsProxy, SiteSettingsAdmin)

class SiteProxyAdmin(admin.ModelAdmin):
    list_display = ('domain', 'name')
    search_fields = ('domain', 'name')

admin.site.register(SiteProxy, SiteProxyAdmin)

# App ordering in admin index: Magic Meow → Accounts → Geavanceerde instellingen → Auth
_original_get_app_list = admin.AdminSite.get_app_list

def _ordered_get_app_list(self, request, app_label=None):
    # Preserve original signature; app_label may be provided by app_index
    app_list = list(_original_get_app_list(self, request, app_label))
    order = {
        'Magic Meow': 0,
        'Accounts': 1,
        'Geavanceerde instellingen': 2,
        'Authenticatie en autorisatie': 3,
        'Authentication and Authorization': 3,
    }
    def key(app):
        return (order.get(app.get('name'), 100), app.get('name'))
    app_list.sort(key=key)
    return app_list

admin.AdminSite.get_app_list = _ordered_get_app_list
