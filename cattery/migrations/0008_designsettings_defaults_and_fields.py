from django.db import migrations, models


def create_default_design(apps, schema_editor):
    Design = apps.get_model('cattery', 'DesignSettings')
    if not Design.objects.exists():
        Design.objects.create()


class Migration(migrations.Migration):
    dependencies = [
        ('cattery', '0007_designsettings'),
    ]

    operations = [
        migrations.AddField(
            model_name='designsettings',
            name='about_height_px',
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name='Over ons hoogte (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='about_width_percent',
            field=models.PositiveIntegerField(default=100, verbose_name='Over ons breedte (%)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='cats_width_percent',
            field=models.PositiveIntegerField(default=100, verbose_name='Onze katten breedte (%)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='features_height_px',
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name='Kenmerken hoogte (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='features_width_percent',
            field=models.PositiveIntegerField(default=100, verbose_name='Kenmerken breedte (%)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='global_max_width',
            field=models.PositiveIntegerField(default=1200, verbose_name='Maximale sitebreedte (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_height_px',
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name='Hero hoogte (px)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_width_percent',
            field=models.PositiveIntegerField(default=100, verbose_name='Hero breedte (%)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='overig_width_percent',
            field=models.PositiveIntegerField(default=100, verbose_name='Overig breedte (%)'),
        ),
        migrations.RunPython(create_default_design, migrations.RunPython.noop),
    ]

