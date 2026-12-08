from django.conf import settings
from django.db import migrations


def normalize(apps, schema_editor):
    alias = schema_editor.connection.alias
    Profile = apps.get_model('accounts', 'UserProfile')
    User = apps.get_model(settings.AUTH_USER_MODEL)
    profiles = Profile.objects.using(alias)
    profiles.exclude(role__in=['student', 'teacher']).update(role='student')
    profiles.filter(role__isnull=True).update(role='student')
    missing = User.objects.using(alias).exclude(pk__in=profiles.values('user_id'))
    profiles.bulk_create([Profile(user_id=pk, role='student') for pk in missing.values_list('pk', flat=True)], batch_size=500)


class Migration(migrations.Migration):
    dependencies = [('accounts', '0001_initial')]
    operations = [migrations.RunPython(normalize)]  # Irreversible: restore backup for rollback.
