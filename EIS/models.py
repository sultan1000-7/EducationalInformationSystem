from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    middle_name = models.CharField(max_length=30, blank=True, null=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True, default='profile_pictures/default_profile_picture.jpg')

    def __str__(self):
        return f'{self.user.username} ({self.role})'


class Course(models.Model):
    course_id = models.AutoField(primary_key=True)  # Уникальный идентификатор курса, автоматически увеличиваемое значение
    title = models.CharField(max_length=255)  # Название курса
    description = models.TextField()  # Описание курса
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'teacher'})  # Преподаватель, ведущий курс (связь с таблицей Users)
    category = models.CharField(max_length=100)  # Категория курса
    created_at = models.DateTimeField(auto_now_add=True)  # Дата создания курса
    updated_at = models.DateTimeField(auto_now=True)  # Дата последнего обновления курса

    def __str__(self):
        return self.title