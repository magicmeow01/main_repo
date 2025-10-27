from django.db import migrations


DEFAULT_HTML = (
    "<!DOCTYPE html>\n<html lang=\"nl\">\n  <body>\n"
    "    <p>Gefeliciteerd {{ user.first_name|default:profile.voornaam }},</p>\n"
    "    <p>Je bent geselecteerd voor de kat <strong>{{ cat.naam }}</strong>. "
    "We nemen telefonisch contact met je op via <strong>{{ profile.telefoon }}</strong>.</p>\n"
    "    <p>Met vriendelijke groet,<br>Magic Meow</p>\n  </body>\n</html>"
)


def prefill_email(apps, schema_editor):
    AdvancedSettings = apps.get_model('cattery', 'AdvancedSettings')
    for obj in AdvancedSettings.objects.all():
        changed = False
        if not (obj.assignment_email_subject or '').strip():
            obj.assignment_email_subject = 'Je bent geselecteerd voor {{ cat.naam }}'
            changed = True
        if not (obj.assignment_email_html or '').strip():
            obj.assignment_email_html = DEFAULT_HTML
            changed = True
        if changed:
            obj.save(update_fields=['assignment_email_subject', 'assignment_email_html'])


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ('cattery', '0012_advancedsettings_assignment_email_html_and_more'),
    ]

    operations = [
        migrations.RunPython(prefill_email, reverse_code=noop),
    ]

