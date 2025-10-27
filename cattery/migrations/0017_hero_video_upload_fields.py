from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cattery', '0016_hero_video_settings'),
    ]

    operations = [
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_poster_upload',
            field=models.ImageField(blank=True, null=True, upload_to='design/', verbose_name='Poster upload (media)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_video_upload',
            field=models.FileField(blank=True, null=True, upload_to='design/', verbose_name='Video upload (media)'),
        ),
    ]

