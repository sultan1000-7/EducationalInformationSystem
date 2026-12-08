from django.db import models
from django.contrib.auth.models import User, AbstractUser


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),

    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    middle_name = models.CharField(max_length=30, blank=True, null=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True,
                                        default='profile_pictures/user.png')

    def __str__(self):
        return f'{self.user.username} ({self.role})'


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Course(models.Model):
    course_id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    course_picture = models.ImageField(upload_to='course_picture/', blank=True, null=True,
                                       default='course_picture/course.jpg')

    # Теперь teacher ссылается на профиль пользователя
    teacher = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'teacher'}
    )

    number_subscribers = models.IntegerField(default=0)
    categories = models.ManyToManyField(Category, related_name='courses')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
