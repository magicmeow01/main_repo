from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('cattery', '0014_design_section_colors'),
    ]

    operations = [
        migrations.AddField(
            model_name='homepage',
            name='carousel_limit',
            field=models.PositiveIntegerField(default=4, verbose_name='Aantal katten in carrousel'),
        ),
    ]
