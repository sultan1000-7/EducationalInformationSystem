from django.db import migrations

MAPPING = [('userprofile', 'accounts'), ('course', 'courses'), ('category', 'courses')]


def forward(apps, schema_editor):
    types = apps.get_model('contenttypes', 'ContentType').objects.using(schema_editor.connection.alias)
    for model, target in MAPPING:
        old = types.filter(app_label='EIS', model=model).first()
        if old is not None:
            if types.filter(app_label=target, model=model).exists():
                raise RuntimeError(f'ContentType conflict for {target}.{model}; restore backup and inspect.')
            types.filter(pk=old.pk).update(app_label=target)


class Migration(migrations.Migration):
    dependencies = [('courses', '0001_initial'), ('accounts', '0002_normalize_profiles'), ('contenttypes', '0002_remove_content_type_name')]
    operations = [migrations.RunPython(forward)]
