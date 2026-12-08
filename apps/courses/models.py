from django.db import models
from apps.accounts.models import UserProfile


class Category(models.Model):
    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        db_table = 'EIS_category'
        ordering = ['name']
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Course(models.Model):
    id = models.AutoField(primary_key=True, db_column='course_id')
    title = models.CharField('Название', max_length=255)
    description = models.TextField('Описание')
    cover = models.ImageField('Обложка', db_column='course_picture', upload_to='course_picture/', blank=True, null=True)
    teacher = models.ForeignKey(UserProfile, on_delete=models.CASCADE, limit_choices_to={'role': 'teacher'}, related_name='teaching_courses')
    # Historical value only: no enrollment data exists to reconstruct it.
    legacy_subscriber_count = models.IntegerField(db_column='number_subscribers', default=0, editable=False)
    categories = models.ManyToManyField(Category, related_name='courses')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'EIS_course'
        ordering = ['-created_at', '-pk']
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсы'

    def __str__(self):
        return self.title
