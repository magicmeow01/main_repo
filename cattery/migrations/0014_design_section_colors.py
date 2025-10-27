from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('cattery', '0013_prefill_assignment_email'),
    ]

    operations = [
        migrations.AddField(
            model_name='designsettings',
            name='about_mid_color',
            field=models.CharField(default='#fff7ed', max_length=7, verbose_name='Over ons: middenkleur (#hex)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='features_mid_color',
            field=models.CharField(default='#fff7ed', max_length=7, verbose_name='Kenmerken: middenkleur (#hex)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_from_color',
            field=models.CharField(default='#fff7ed', max_length=7, verbose_name='Hero: startkleur (#hex)'),
        ),
        migrations.AddField(
            model_name='designsettings',
            name='hero_to_color',
            field=models.CharField(default='#fef3c7', max_length=7, verbose_name='Hero: eindkleur (#hex)'),
        ),
    ]

