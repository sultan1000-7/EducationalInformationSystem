from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('accounts', '0002_normalize_profiles'), ('courses', '0002_move_content_types')]
    operations = [
        migrations.AlterField(model_name='userprofile', name='role', field=models.CharField('Роль', max_length=10, choices=[('student', 'Студент'), ('teacher', 'Преподаватель')], default='student')),
        migrations.AddConstraint(model_name='userprofile', constraint=models.CheckConstraint(condition=models.Q(role__in=['student', 'teacher']), name='accounts_valid_role')),
    ]
