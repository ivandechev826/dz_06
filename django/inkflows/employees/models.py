from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class Skill(models.Model):
    LEVEL_CHOICES = [
        ('junior', 'Junior'),
        ('middle', 'Middle'),
        ('senior', 'Senior'),]

    name = models.CharField(max_length=100, verbose_name='Название навыка')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES,default='junior',verbose_name='Уровень')

    class Meta:
        verbose_name = 'Навык'
        verbose_name_plural = 'Навыки'

    def __str__(self):
        return f"{self.name} ({self.get_level_display()})"

class EmployeeImage(models.Model):
    image = models.ImageField(upload_to='employees/', verbose_name='Изображение')
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата загрузки')

    class Meta:
        verbose_name = 'Изображение сотрудника'
        verbose_name_plural = 'Изображения сотрудников'
        ordering = ['uploaded_at']

    def __str__(self):
        return f"Изображение {self.id}"

class Employee(models.Model):
    GENDER_CHOICES = [
        ('M', 'Мужской'),
        ('F', 'Женский'),]

    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    gender = models.CharField(max_length=1,choices=GENDER_CHOICES,verbose_name='Пол')
    table_number = models.IntegerField(verbose_name='Номер стола')
    skills = models.ManyToManyField(Skill,related_name='employees',verbose_name='Навыки')
    images = models.ManyToManyField(EmployeeImage,related_name='employees',verbose_name='Изображения')
    hire_date = models.DateField( default=timezone.now, verbose_name='Дата приёма на работу')

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
        ordering = ['-hire_date']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def get_experience_days(self):
        return (timezone.now().date() - self.hire_date).days

    def get_first_image(self):
        return self.images.first()

    def clean(self):
        super().clean()
        self._validate_table_number()

    def _validate_table_number(self):
        if not self.table_number:
            return
        if self.pk:
            current_skills = self.skills.all()
        else:
            return

        dev_test_skills = [
            'тестирование', 'разработка', 'testing',
            'development', 'тестировщик', 'разработчик']
        current_is_dev_or_tester = any(skill.name.lower() in dev_test_skills for skill in current_skills)

        if not current_is_dev_or_tester:
            return

        adjacent_tables = [self.table_number - 1, self.table_number + 1]
        adjacent_employees = Employee.objects.filter(table_number__in=adjacent_tables).exclude(pk=self.pk).prefetch_related('skills')

        for employee in adjacent_employees:
            for skill in employee.skills.all():
                if skill.name.lower() in dev_test_skills:
                    raise ValidationError(
                        f'За соседним столом {employee.table_number} сидит '
                        f'{employee.first_name} {employee.last_name} '
                        f'с навыком "{skill.name}". '
                        f'Тестировщики и разработчики не могут '
                        f'сидеть за соседними столами.')

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)

        if not is_new:
            try:
                self._validate_table_number()
            except ValidationError as e:
                raise e