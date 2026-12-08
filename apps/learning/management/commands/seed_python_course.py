from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.accounts.models import UserProfile
from apps.courses.models import Category, Course
from apps.learning.models import AnswerOption, Question, Topic
from apps.learning.python_curriculum import CURRICULUM

TITLE = 'Python с нуля: основы программирования'
DESCRIPTION = ('Практический вводный курс для студентов без опыта программирования. '
               'От установки Python и первой программы до коллекций, функций, работы с файлами '
               'и основ ООП. 13 тем, самостоятельные упражнения с примерами решений и проверочные задания. '
               'Итоговый проект — консольный журнал успеваемости. Для практики понадобится локальный Python 3.')


class Command(BaseCommand):
    help = 'Create the Python course, without modifying an existing course or previous attempts.'

    def add_arguments(self, parser):
        parser.add_argument('--teacher', help='Username of an existing teacher. Required when multiple teachers exist.')

    @transaction.atomic
    def handle(self, *args, **options):
        teachers = UserProfile.objects.filter(role=UserProfile.Role.TEACHER).select_related('user')
        if options['teacher']:
            teachers = teachers.filter(user__username=options['teacher'])
        teacher = teachers.first()
        if teacher is None or teachers.count() != 1:
            raise CommandError('Укажите --teacher ИМЯ существующего преподавателя. Назначить роль можно через Django admin.')
        existing = list(Course.objects.filter(title=TITLE, teacher=teacher)[:2])
        if existing:
            if len(existing) == 1 and existing[0].topics.filter(is_published=True).count() == len(CURRICULUM):
                self.stdout.write(self.style.SUCCESS(f'Курс уже существует: /courses/{existing[0].pk}/. Данные не изменены.'))
                return
            raise CommandError('Курс с таким названием уже существует. Проверьте его содержание вручную; перезапись запрещена.')
        category, _ = Category.objects.get_or_create(name='Программирование')
        course = Course.objects.create(title=TITLE, description=DESCRIPTION, teacher=teacher)
        course.categories.add(category)
        count = 0
        for position, item in enumerate(CURRICULUM, 1):
            topic = Topic.objects.create(course=course, position=position, is_published=True,
                **{key: value for key, value in item.items() if key != 'questions'})
            for i, data in enumerate(item['questions'], 1):
                question = Question.objects.create(topic=topic, key=f'q{i}', prompt=data['prompt'], code=data['code'], explanation=data['explanation'])
                AnswerOption.objects.bulk_create([AnswerOption(question=question, text=text, is_correct=j == 0) for j, text in enumerate(data['options'])])
                count += 1
        self.stdout.write(self.style.SUCCESS(f'Создан курс: /courses/{course.pk}/; тем: {len(CURRICULUM)}, вопросов: {count}.'))
