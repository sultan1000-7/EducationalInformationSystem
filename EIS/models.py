from django.db import models

class User(models.Model):
    user_id = models.AutoField(primary_key=True)  # Уникальный идентификатор, автоматически увеличиваемое значение
    username = models.CharField(max_length=150, unique=True)  # Имя пользователя, уникальное
    password = models.CharField(max_length=255)  # Пароль
    email = models.EmailField(unique=True)  # Электронная почта, уникальная
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)  # Роль пользователя
    first_name = models.CharField(max_length=100)  # Имя
    last_name = models.CharField(max_length=100)  # Фамилия
    date_of_birth = models.DateField()  # Дата рождения
    date_joined = models.DateTimeField(auto_now_add=True)  # Дата регистрации, автоматически устанавливается
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)  # Фото профиля

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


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