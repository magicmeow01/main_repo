from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cattery', '0015_homepage_carousel_limit'),
    ]

    operations = [
        migrations.AddField(
            model_name='designsettings',
            name='hero_ambient_blur_px',
            field=models.PositiveIntegerField(default=40, verbose_name='Gloed blur (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_ambient_enabled',
            field=models.BooleanField(default=True, verbose_name='Achtergrondgloed inschakelen'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_ambient_height_pct',
            field=models.PositiveIntegerField(default=140, verbose_name='Gloed hoogte (%)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_ambient_opacity_pct',
            field=models.PositiveIntegerField(default=70, verbose_name='Gloed opacity (%)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_ambient_scale_pct',
            field=models.PositiveIntegerField(default=110, verbose_name='Gloed scale (%)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_ambient_width_pct',
            field=models.PositiveIntegerField(default=110, verbose_name='Gloed breedte (%)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_edge_fade_bottom_px',
            field=models.PositiveIntegerField(default=24, verbose_name='Mask bottom fade (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_edge_fade_enabled',
            field=models.BooleanField(default=True, verbose_name='Randvervaging (mask)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_edge_fade_top_px',
            field=models.PositiveIntegerField(default=24, verbose_name='Mask top fade (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_autoplay',
            field=models.BooleanField(default=True, verbose_name='Autoplay'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_controls',
            field=models.BooleanField(default=False, verbose_name='Videobediening tonen'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_enabled',
            field=models.BooleanField(default=True, verbose_name='Hero video inschakelen'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_full_bleed',
            field=models.BooleanField(default=True, verbose_name='Volledige breedte (full‑bleed)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_height_vw',
            field=models.PositiveIntegerField(default=28, verbose_name='Hoogte bij vw (bijv. 28)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_loop',
            field=models.BooleanField(default=True, verbose_name='Loop'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_max_height_px',
            field=models.PositiveIntegerField(default=360, verbose_name='Max hoogte (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_min_height_px',
            field=models.PositiveIntegerField(default=180, verbose_name='Min hoogte (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_muted',
            field=models.BooleanField(default=True, verbose_name='Muted'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_object_fit',
            field=models.CharField(choices=[('cover', 'cover'), ('contain', 'contain'), ('fill', 'fill')], default='cover', max_length=10, verbose_name='Object-fit'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_object_position',
            field=models.CharField(default='center', max_length=50, verbose_name='Object-position (CSS)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_poster',
            field=models.CharField(blank=True, max_length=300, verbose_name='Poster (static)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_playsinline',
            field=models.BooleanField(default=True, verbose_name='Playsinline (mobiel)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_static_path',
            field=models.CharField(default='videos/Front_Video_loop_01.mp4', max_length=300, verbose_name='Videopad (static)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_white_fade_bottom_px',
            field=models.PositiveIntegerField(default=48, verbose_name='Onderste gradient hoogte (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_white_fade_enabled',
            field=models.BooleanField(default=True, verbose_name='Witte gradient-balken tonen'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_white_fade_top_px',
            field=models.PositiveIntegerField(default=48, verbose_name='Bovenste gradient hoogte (px)'),
        ),
    ]

