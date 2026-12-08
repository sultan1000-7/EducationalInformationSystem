from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [('accounts', '0003_role_constraint'), ('courses', '0002_move_content_types')]
    operations = [
        migrations.CreateModel(name='Enrollment', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('enrolled_at', models.DateTimeField(auto_now_add=True)),
            ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='enrollments', to='courses.course')),
            ('student', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='enrollments', to='accounts.userprofile')),
        ], options={'ordering': ['-enrolled_at', '-pk'], 'constraints': [models.UniqueConstraint(fields=('student', 'course'), name='learning_unique_enrollment')]}),
        migrations.CreateModel(name='Topic', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('slug', models.SlugField()), ('title', models.CharField(max_length=180)), ('position', models.PositiveIntegerField()),
            ('duration_minutes', models.PositiveIntegerField(default=20)), ('summary', models.TextField()),
            ('content', models.JSONField(default=list)), ('is_published', models.BooleanField(default=False)),
            ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='topics', to='courses.course')),
        ], options={'ordering': ['position', 'pk'], 'constraints': [models.UniqueConstraint(fields=('course', 'slug'), name='learning_unique_topic_slug'), models.UniqueConstraint(fields=('course', 'position'), name='learning_unique_topic_position')]}),
        migrations.CreateModel(name='Question', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('key', models.SlugField()), ('prompt', models.TextField()), ('code', models.TextField(blank=True)), ('explanation', models.TextField()),
            ('topic', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='questions', to='learning.topic')),
        ], options={'constraints': [models.UniqueConstraint(fields=('topic', 'key'), name='learning_unique_question_key')]}),
        migrations.CreateModel(name='AnswerOption', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('text', models.CharField(max_length=500)), ('is_correct', models.BooleanField(default=False)),
            ('question', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='options', to='learning.question')),
        ]),
        migrations.CreateModel(name='Attempt', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('started_at', models.DateTimeField(auto_now_add=True)), ('completed_at', models.DateTimeField(blank=True, null=True)),
            ('correct_count', models.PositiveIntegerField(default=0)), ('total_count', models.PositiveIntegerField(default=5)),
            ('enrollment', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='attempts', to='learning.enrollment')),
            ('topic', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='attempts', to='learning.topic')),
        ], options={'ordering': ['-started_at', '-pk'], 'constraints': [models.UniqueConstraint(condition=models.Q(completed_at__isnull=True), fields=('enrollment', 'topic'), name='learning_one_open_attempt'), models.CheckConstraint(condition=models.Q(total_count__gt=0, correct_count__lte=models.F('total_count')), name='learning_valid_score')]}),
        migrations.CreateModel(name='AttemptAnswer', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('position', models.PositiveIntegerField()), ('prompt', models.TextField()), ('code', models.TextField(blank=True)),
            ('explanation', models.TextField()), ('options', models.JSONField(default=list)),
            ('selected_index', models.PositiveIntegerField(blank=True, null=True)), ('is_correct', models.BooleanField(blank=True, null=True)),
            ('attempt', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='answers', to='learning.attempt')),
            ('question', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='learning.question')),
        ], options={'ordering': ['position'], 'constraints': [models.UniqueConstraint(fields=('attempt', 'position'), name='learning_unique_answer_position'), models.UniqueConstraint(fields=('attempt', 'question'), name='learning_unique_attempt_question')]}),
    ]
