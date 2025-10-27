from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cattery', '0017_hero_video_upload_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='designsettings',
            name='hero_header_overlap_px',
            field=models.PositiveIntegerField(default=64, verbose_name='Header-overlap op video (px)'),
        ),
    ]
