from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [('accounts', '0001_initial')]
    operations = [migrations.SeparateDatabaseAndState(database_operations=[], state_operations=[
        migrations.CreateModel(name='Category', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('name', models.CharField('Название', max_length=100, unique=True)),
        ], options={'db_table': 'EIS_category', 'ordering': ['name'], 'verbose_name': 'Категория', 'verbose_name_plural': 'Категории'}),
        migrations.CreateModel(name='Course', fields=[
            ('id', models.AutoField(db_column='course_id', primary_key=True, serialize=False)),
            ('title', models.CharField('Название', max_length=255)),
            ('description', models.TextField('Описание')),
            ('cover', models.ImageField('Обложка', db_column='course_picture', upload_to='course_picture/', blank=True, null=True)),
            ('teacher', models.ForeignKey(limit_choices_to={'role': 'teacher'}, on_delete=django.db.models.deletion.CASCADE, related_name='teaching_courses', to='accounts.userprofile')),
            ('legacy_subscriber_count', models.IntegerField(db_column='number_subscribers', default=0, editable=False)),
            ('categories', models.ManyToManyField(related_name='courses', to='courses.category')),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('updated_at', models.DateTimeField(auto_now=True)),
        ], options={'db_table': 'EIS_course', 'ordering': ['-created_at', '-pk'], 'verbose_name': 'Курс', 'verbose_name_plural': 'Курсы'}),
    ])]
