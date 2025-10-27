from django.conf import settings
from django.db import models
from django.urls import reverse


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile', verbose_name='Gebruiker')
    voornaam = models.CharField('Voornaam', max_length=150)
    achternaam = models.CharField('Achternaam', max_length=150)
    telefoon = models.CharField('Telefoon', max_length=20)
    straat = models.CharField('Straat', max_length=255)
    huisnummer = models.CharField('Huisnummer', max_length=10)
    postcode = models.CharField('Postcode', max_length=7)
    woonplaats = models.CharField('Woonplaats', max_length=100)
    motivatie = models.TextField('Motivatie', max_length=1000)
    foto = models.ImageField('Profielfoto', upload_to='profiles/', null=True, blank=True)
    created_at = models.DateTimeField('Aangemaakt op', auto_now_add=True)
    updated_at = models.DateTimeField('Bijgewerkt op', auto_now=True)

    def __str__(self) -> str:
        return f"{self.voornaam} {self.achternaam}"

    class Meta:
        verbose_name = 'Profiel'
        verbose_name_plural = 'Profielen'


class Cat(models.Model):
    class Geslacht(models.TextChoices):
        KATER = 'Kater', 'Kater'
        POES = 'Poes', 'Poes'

    class Status(models.TextChoices):
        LISTED = 'Listed', 'Beschikbaar'
        ASSIGNED = 'Assigned', 'Gereserveerd'
        ADOPTED = 'Adopted', 'Geadopteerd'

    naam = models.CharField('Naam', max_length=150)
    geslacht = models.CharField('Geslacht', max_length=10, choices=Geslacht.choices)
    ras = models.CharField('Ras', max_length=150)
    leeftijd_maanden = models.PositiveIntegerField('Leeftijd (maanden)')
    omschrijving = models.TextField('Omschrijving')
    foto = models.ImageField('Foto', upload_to='cats/')
    status = models.CharField('Status', max_length=10, choices=Status.choices, default=Status.LISTED)
    created_at = models.DateTimeField('Aangemaakt op', auto_now_add=True)

    def __str__(self) -> str:
        return self.naam

    def get_absolute_url(self) -> str:
        return reverse('cat_detail', args=[self.pk])

    class Meta:
        verbose_name = 'Kat'
        verbose_name_plural = 'Katten'


class CatSubscription(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Gebruiker')
    cat = models.ForeignKey(Cat, on_delete=models.CASCADE, related_name='subscriptions', verbose_name='Kat')
    created_at = models.DateTimeField('Aangemaakt op', auto_now_add=True)

    class Meta:
        unique_together = ('user', 'cat')
        verbose_name = 'Inschrijving'
        verbose_name_plural = 'Inschrijvingen'

    def __str__(self) -> str:
        return f"{self.user} → {self.cat}"


class CatAssignment(models.Model):
    cat = models.ForeignKey(Cat, on_delete=models.CASCADE, related_name='assignments', verbose_name='Kat')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cat_assignments', verbose_name='Gebruiker')
    assigned_at = models.DateTimeField('Toegewezen op', auto_now_add=True)
    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='assigned_cats', verbose_name='Toegewezen door')

    def __str__(self) -> str:
        return f"{self.cat} → {self.user} ({self.assigned_at:%Y-%m-%d})"

    class Meta:
        verbose_name = 'Toewijzing'
        verbose_name_plural = 'Toewijzingen'


class CatPhoto(models.Model):
    cat = models.ForeignKey(Cat, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='cats/extra/')
    caption = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Katafbeelding'
        verbose_name_plural = 'Katafbeeldingen'

    def __str__(self) -> str:
        return f"Foto van {self.cat.naam}"


class HomePage(models.Model):
    # Pagina
    page_title = models.CharField(
        max_length=120,
        default='Startpagina - Magic Meow',
        verbose_name='Paginatitel',
        help_text='Titel in het browsertabblad voor de startpagina.'
    )
    # Hero
    hero_title = models.CharField(max_length=120, default='Welkom bij Magic Meow')
    hero_subtitle = models.CharField(max_length=240, default='Adopteer jouw nieuwe maatje. Bekijk de beschikbare katten hieronder.')
    hero_image = models.ImageField(upload_to='design/', null=True, blank=True)

    # Features (3 kolommen)
    feature1_icon = models.CharField(max_length=10, default='❤️')
    feature1_title = models.CharField(max_length=80, default='Onze passie')
    feature1_text = models.CharField(max_length=160, default='We hebben een diepe liefde voor raszuivere katten.')

    feature2_icon = models.CharField(max_length=10, default='🧬')
    feature2_title = models.CharField(max_length=80, default='Gezonde lijnen')
    feature2_text = models.CharField(max_length=160, default='Kittens worden zorgvuldig gesocialiseerd en verzorgd.')

    feature3_icon = models.CharField(max_length=10, default='🏠')
    feature3_title = models.CharField(max_length=80, default='Veilige herplaatsing')
    feature3_text = models.CharField(max_length=160, default='Wij zorgen dat onze kittens een liefdevol thuis krijgen.')

    # Over ons
    about_title = models.CharField(max_length=120, default='Over ons')
    about_text = models.TextField(default='Wij fokken gezonde en sociale katten en kittens in een liefdevolle omgeving.')
    about_image = models.ImageField(upload_to='design/', null=True, blank=True)

    # Overig
    selection_title = models.CharField(max_length=120, default='Beschikbare kittens')
    extra_threshold = models.PositiveIntegerField(default=6, help_text='Aantal katten nodig om extra grid te tonen')
    full_width = models.BooleanField(default=False, help_text='Gebruik volledige paginabreedte voor de homepage')
    carousel_limit = models.PositiveIntegerField(default=4, verbose_name='Aantal katten in carrousel')

    # Sectiegroottes (px)
    hero_min_height = models.PositiveIntegerField(default=480, help_text='Minimale hoogte van de hero (px)')
    features_padding_y = models.PositiveIntegerField(default=64, help_text='Verticale padding bij features sectie (px)')
    about_min_height = models.PositiveIntegerField(default=560, help_text='Minimale hoogte van de Over ons sectie (px)')
    about_image_offset = models.IntegerField(default=0, help_text='Verplaats afbeelding horizontaal (% van -50 tot 50)')
    about_text_offset = models.IntegerField(default=0, help_text='Verplaats tekst horizontaal (% van -50 tot 50)')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Homepagina'
        verbose_name_plural = 'Homepagina'

    def __str__(self) -> str:
        return 'Instellingen homepagina'

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class SiteSettings(models.Model):
    maintenance_mode = models.BooleanField(default=False, verbose_name='Onderhoudsmodus inschakelen')
    maintenance_title = models.CharField(max_length=120, default='Onderhoud', verbose_name='Titel')
    maintenance_message = models.TextField(
        default='De website is tijdelijk niet beschikbaar wegens onderhoud. Probeer het later nog eens.',
        verbose_name='Bericht'
    )
    allow_admin_access = models.BooleanField(
        default=True, verbose_name='Admin toegankelijk',
        help_text='Sta toegang tot /admin toe zodat beheerders onderhoud kunnen beëindigen.'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Site-instellingen'
        verbose_name_plural = 'Site-instellingen'

    def __str__(self) -> str:
        return 'Site-instellingen'

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class DesignSettings(models.Model):
    # Kleuren (hex)
    accent = models.CharField(max_length=7, default='#f59e0b', verbose_name='Accentkleur (#hex)')
    accent_light = models.CharField(max_length=7, default='#fff7ed', verbose_name='Lichte accentkleur (#hex)')
    accent_mid = models.CharField(max_length=7, default='#fef3c7', verbose_name='Middel accentkleur (#hex)')

    # Kleuren per sectie
    hero_from_color = models.CharField(max_length=7, default='#fff7ed', verbose_name='Hero: startkleur (#hex)')
    hero_to_color = models.CharField(max_length=7, default='#fef3c7', verbose_name='Hero: eindkleur (#hex)')
    features_mid_color = models.CharField(max_length=7, default='#fff7ed', verbose_name='Kenmerken: middenkleur (#hex)')
    about_mid_color = models.CharField(max_length=7, default='#fff7ed', verbose_name='Over ons: middenkleur (#hex)')

    # Secties zichtbaarheid en volgorde
    show_hero = models.BooleanField(default=True, verbose_name='Hero tonen')
    show_features = models.BooleanField(default=True, verbose_name='Kenmerken tonen')
    show_cats = models.BooleanField(default=True, verbose_name='Onze katten tonen')
    show_overig = models.BooleanField(default=True, verbose_name='Overig blok tonen (extra + selectie)')
    show_about = models.BooleanField(default=True, verbose_name='Over ons tonen')
    section_order = models.CharField(
        max_length=100,
        default='hero,features,cats,overig,about',
        help_text='Komma-gescheiden volgorde. Toegestaan: hero, features, cats, overig, about'
    )

    # Globale breedte
    global_max_width = models.PositiveIntegerField(default=1200, verbose_name='Maximale sitebreedte (px)')

    # Sectie-breedtes (% van globale breedte)
    hero_width_percent = models.PositiveIntegerField(default=100, verbose_name='Hero breedte (%)')
    features_width_percent = models.PositiveIntegerField(default=100, verbose_name='Kenmerken breedte (%)')
    cats_width_percent = models.PositiveIntegerField(default=100, verbose_name='Onze katten breedte (%)')
    overig_width_percent = models.PositiveIntegerField(default=100, verbose_name='Overig breedte (%)')
    about_width_percent = models.PositiveIntegerField(default=100, verbose_name='Over ons breedte (%)')

    # Optionele hoogtes (px). Indien leeg, wordt Homepagina gebruikt.
    hero_height_px = models.PositiveIntegerField(null=True, blank=True, verbose_name='Hero hoogte (px)')
    features_height_px = models.PositiveIntegerField(null=True, blank=True, verbose_name='Kenmerken hoogte (px)')
    about_height_px = models.PositiveIntegerField(null=True, blank=True, verbose_name='Over ons hoogte (px)')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Hero video-instellingen
    hero_video_enabled = models.BooleanField(default=True, verbose_name='Hero video inschakelen')
    hero_video_static_path = models.CharField(
        max_length=300,
        default='videos/Front_Video_loop_01.mp4',
        verbose_name='Videopad (static)'
    )
    hero_video_poster = models.CharField(max_length=300, blank=True, verbose_name='Poster (static)')
    hero_video_upload = models.FileField(upload_to='design/', null=True, blank=True, verbose_name='Video upload (media)')
    hero_video_poster_upload = models.ImageField(upload_to='design/', null=True, blank=True, verbose_name='Poster upload (media)')

    hero_video_autoplay = models.BooleanField(default=True, verbose_name='Autoplay')
    hero_video_muted = models.BooleanField(default=True, verbose_name='Muted')
    hero_video_loop = models.BooleanField(default=True, verbose_name='Loop')
    hero_video_playsinline = models.BooleanField(default=True, verbose_name='Playsinline (mobiel)')
    hero_video_controls = models.BooleanField(default=False, verbose_name='Videobediening tonen')

    hero_video_object_fit = models.CharField(
        max_length=10,
        choices=(('cover', 'cover'), ('contain', 'contain'), ('fill', 'fill')),
        default='cover',
        verbose_name='Object-fit'
    )
    hero_video_object_position = models.CharField(
        max_length=50,
        default='center',
        verbose_name='Object-position (CSS)'
    )

    hero_video_min_height_px = models.PositiveIntegerField(default=180, verbose_name='Min hoogte (px)')
    hero_video_height_vw = models.PositiveIntegerField(default=28, verbose_name='Hoogte bij vw (bijv. 28)')
    hero_video_max_height_px = models.PositiveIntegerField(default=360, verbose_name='Max hoogte (px)')
    hero_video_full_bleed = models.BooleanField(default=True, verbose_name='Volledige breedte (full‑bleed)')

    # Ambient backlight/gloed
    hero_ambient_enabled = models.BooleanField(default=True, verbose_name='Achtergrondgloed inschakelen')
    hero_ambient_blur_px = models.PositiveIntegerField(default=40, verbose_name='Gloed blur (px)')
    hero_ambient_opacity_pct = models.PositiveIntegerField(default=70, verbose_name='Gloed opacity (%)')
    hero_ambient_scale_pct = models.PositiveIntegerField(default=110, verbose_name='Gloed scale (%)')
    hero_ambient_width_pct = models.PositiveIntegerField(default=110, verbose_name='Gloed breedte (%)')
    hero_ambient_height_pct = models.PositiveIntegerField(default=140, verbose_name='Gloed hoogte (%)')

    # Randen/fades
    hero_edge_fade_enabled = models.BooleanField(default=True, verbose_name='Randvervaging (mask)')
    hero_edge_fade_top_px = models.PositiveIntegerField(default=24, verbose_name='Mask top fade (px)')
    hero_edge_fade_bottom_px = models.PositiveIntegerField(default=24, verbose_name='Mask bottom fade (px)')
    hero_white_fade_enabled = models.BooleanField(default=True, verbose_name='Witte gradient-balken tonen')
    hero_white_fade_top_px = models.PositiveIntegerField(default=48, verbose_name='Bovenste gradient hoogte (px)')
    hero_white_fade_bottom_px = models.PositiveIntegerField(default=48, verbose_name='Onderste gradient hoogte (px)')

    # Overlap met header
    hero_header_overlap_px = models.PositiveIntegerField(default=64, verbose_name='Header-overlap op video (px)')

    class Meta:
        verbose_name = 'Ontwerp-instellingen'
        verbose_name_plural = 'Ontwerp-instellingen'

    def __str__(self) -> str:
        return 'Ontwerp-instellingen'

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class AdvancedSettings(models.Model):
    # Omgeving/.env waarden
    secret_key = models.CharField(max_length=200, verbose_name='SECRET_KEY', blank=True)
    debug = models.BooleanField(default=True, verbose_name='DEBUG')
    allowed_hosts = models.CharField(max_length=500, verbose_name='ALLOWED_HOSTS', help_text='Komma-gescheiden hostnamen', blank=True)
    database_url = models.CharField(max_length=500, verbose_name='DATABASE_URL', blank=True)

    # E-mail
    email_backend = models.CharField(max_length=200, verbose_name='EMAIL_BACKEND', blank=True, default='django.core.mail.backends.console.EmailBackend')
    email_host = models.CharField(max_length=200, verbose_name='EMAIL_HOST', blank=True)
    email_port = models.PositiveIntegerField(verbose_name='EMAIL_PORT', default=587)
    email_host_user = models.CharField(max_length=200, verbose_name='EMAIL_HOST_USER', blank=True)
    email_host_password = models.CharField(max_length=200, verbose_name='EMAIL_HOST_PASSWORD', blank=True)
    email_use_tls = models.BooleanField(default=True, verbose_name='EMAIL_USE_TLS')
    email_use_ssl = models.BooleanField(default=False, verbose_name='EMAIL_USE_SSL')
    default_from_email = models.CharField(max_length=200, verbose_name='DEFAULT_FROM_EMAIL', default='no-reply@example.com')

    # Google login (allauth)
    google_enabled = models.BooleanField(default=False, verbose_name='Google inloggen inschakelen')
    google_client_id = models.CharField(max_length=255, blank=True, verbose_name='Google Client ID')
    google_client_secret = models.CharField(max_length=255, blank=True, verbose_name='Google Client Secret')

    # Beveiliging
    captcha_enabled = models.BooleanField(default=False, verbose_name='Onzichtbare reCAPTCHA inschakelen')
    captcha_site_key = models.CharField(max_length=255, blank=True, verbose_name='reCAPTCHA site key')
    captcha_secret_key = models.CharField(max_length=255, blank=True, verbose_name='reCAPTCHA secret key')

    brute_force_enabled = models.BooleanField(default=True, verbose_name='Bescherming tegen brute-force inloggen')
    brute_force_scope = models.CharField(
        max_length=20,
        choices=(('ip', 'Per IP-adres'), ('account', 'Per account (e‑mail)'), ('ip_or_account', 'IP of account')),
        default='ip_or_account',
        verbose_name='Blokkeerscope'
    )
    brute_force_max_attempts = models.PositiveIntegerField(default=5, verbose_name='Max mislukte pogingen')
    brute_force_lock_minutes = models.PositiveIntegerField(default=15, verbose_name='Blokkade (minuten)')

    # E-mail sjablonen
    assignment_email_subject = models.CharField(
        max_length=200,
        default='Je bent geselecteerd voor {{ cat.naam }}',
        verbose_name='Onderwerp toewijzingsmail'
    )
    assignment_email_html = models.TextField(
        blank=True,
        verbose_name='HTML toewijzingsmail',
        help_text='Django-template toegestaan. Variabelen: user, profile, cat.'
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Geavanceerde instellingen'
        verbose_name_plural = 'Geavanceerde instellingen'

    def __str__(self) -> str:
        return 'Geavanceerde instellingen'

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
