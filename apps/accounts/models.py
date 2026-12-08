from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    class Role(models.TextChoices):
        STUDENT = 'student', 'Студент'
        TEACHER = 'teacher', 'Преподаватель'

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    middle_name = models.CharField('Отчество', max_length=30, blank=True, null=True)
    role = models.CharField('Роль', max_length=10, choices=Role.choices, default=Role.STUDENT)
    date_of_birth = models.DateField('Дата рождения', blank=True, null=True)
    avatar = models.ImageField('Изображение профиля', db_column='profile_picture', upload_to='profile_pictures/', blank=True, null=True)

    class Meta:
        db_table = 'EIS_userprofile'
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'
        constraints = [models.CheckConstraint(condition=models.Q(role__in=['student', 'teacher']), name='accounts_valid_role')]

    def __str__(self):
        return self.user.get_username()

    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER
