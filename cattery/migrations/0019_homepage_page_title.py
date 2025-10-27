from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cattery', '0018_hero_header_overlap'),
    ]

    operations = [
        migrations.AddField(
            model_name='homepage',
            name='page_title',
            field=models.CharField(
                default='Startpagina - Magic Meow',
                help_text='Titel in het browsertabblad voor de startpagina.',
                max_length=120,
                verbose_name='Paginatitel',
            ),
        ),
    ]

