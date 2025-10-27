from django.db import migrations


def create_default_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')
    ContentType = apps.get_model('contenttypes', 'ContentType')

    # Ensure groups exist
    gebruikers, _ = Group.objects.get_or_create(name='Gebruikers')
    beheerders, _ = Group.objects.get_or_create(name='Beheerders')

    # Assign helpful default perms to 'Gebruikers'
    try:
        cat_ct = ContentType.objects.get(app_label='cattery', model='cat')
        sub_ct = ContentType.objects.get(app_label='cattery', model='catsubscription')
        perms = []
        for codename in ('view_cat',):
            p = Permission.objects.get(codename=codename, content_type=cat_ct)
            perms.append(p)
        for codename in ('add_catsubscription', 'view_catsubscription'):
            p = Permission.objects.get(codename=codename, content_type=sub_ct)
            perms.append(p)
        for p in perms:
            gebruikers.permissions.add(p)
    except Exception:
        # If permissions are not available yet, ignore silently
        pass


def remove_default_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name__in=['Gebruikers', 'Beheerders']).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('cattery', '0009_advancedsettings_alter_homepage_hero_title'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(create_default_groups, reverse_code=remove_default_groups),
    ]

