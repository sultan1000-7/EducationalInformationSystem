from django.db import models


class Enrollment(models.Model):
    student = models.ForeignKey('accounts.UserProfile', on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey('courses.Course', on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['student', 'course'], name='learning_unique_enrollment')]
        ordering = ['-enrolled_at', '-pk']

    def __str__(self):
        return f'{self.student} — {self.course}'


class Topic(models.Model):
    course = models.ForeignKey('courses.Course', on_delete=models.CASCADE, related_name='topics')
    slug = models.SlugField()
    title = models.CharField(max_length=180)
    position = models.PositiveIntegerField()
    duration_minutes = models.PositiveIntegerField(default=20)
    summary = models.TextField()
    # Structured blocks: headings, paragraphs, code and practice. Rendered with autoescape.
    content = models.JSONField(default=list)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ['position', 'pk']
        constraints = [
            models.UniqueConstraint(fields=['course', 'slug'], name='learning_unique_topic_slug'),
            models.UniqueConstraint(fields=['course', 'position'], name='learning_unique_topic_position'),
        ]

    def __str__(self):
        return f'{self.course}: {self.title}'


class Question(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='questions')
    key = models.SlugField()
    prompt = models.TextField()
    code = models.TextField(blank=True)
    explanation = models.TextField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=['topic', 'key'], name='learning_unique_question_key')]

    def __str__(self):
        return self.prompt[:80]


class AnswerOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text


class Attempt(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='attempts')
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT, related_name='attempts')
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    correct_count = models.PositiveIntegerField(default=0)
    total_count = models.PositiveIntegerField(default=5)

    class Meta:
        ordering = ['-started_at', '-pk']
        constraints = [
            models.UniqueConstraint(fields=['enrollment', 'topic'], condition=models.Q(completed_at__isnull=True), name='learning_one_open_attempt'),
            models.CheckConstraint(condition=models.Q(total_count__gt=0, correct_count__lte=models.F('total_count')), name='learning_valid_score'),
        ]

    @property
    def percent(self):
        return round(self.correct_count * 100 / self.total_count)

    @property
    def passed(self):
        return self.completed_at is not None and self.correct_count * 5 >= self.total_count * 4


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    position = models.PositiveIntegerField()
    prompt = models.TextField()
    code = models.TextField(blank=True)
    explanation = models.TextField()
    # Snapshot protects previously issued questions from subsequent course edits.
    options = models.JSONField(default=list)
    selected_index = models.PositiveIntegerField(null=True, blank=True)
    is_correct = models.BooleanField(null=True, blank=True)

    class Meta:
        ordering = ['position']
        constraints = [
            models.UniqueConstraint(fields=['attempt', 'position'], name='learning_unique_answer_position'),
            models.UniqueConstraint(fields=['attempt', 'question'], name='learning_unique_attempt_question'),
        ]
