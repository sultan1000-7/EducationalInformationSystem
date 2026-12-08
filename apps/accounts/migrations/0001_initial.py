from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [('EIS', '0012_move_model_state'), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.SeparateDatabaseAndState(database_operations=[], state_operations=[
        migrations.CreateModel(name='UserProfile', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('middle_name', models.CharField('Отчество', max_length=30, blank=True, null=True)),
            ('role', models.CharField('Роль', max_length=10, choices=[('student', 'Студент'), ('teacher', 'Преподаватель')], default='student', blank=True, null=True)),
            ('date_of_birth', models.DateField('Дата рождения', blank=True, null=True)),
            ('avatar', models.ImageField('Изображение профиля', db_column='profile_picture', upload_to='profile_pictures/', blank=True, null=True)),
            ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='profile', to=settings.AUTH_USER_MODEL)),
        ], options={'db_table': 'EIS_userprofile', 'verbose_name': 'Профиль', 'verbose_name_plural': 'Профили'}),
    ])]
