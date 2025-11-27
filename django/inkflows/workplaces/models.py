from django.db import models
from employees.models import Employee

class Workplace(models.Model):
    table_number = models.IntegerField(unique=True, verbose_name='Номер стола')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        verbose_name = 'Рабочее место'
        verbose_name_plural = 'Рабочие места'

    def __str__(self):
        return f"Стол {self.table_number}"

    def get_employee(self):
        try:
            return Employee.objects.get(table_number=self.table_number)
        except Employee.DoesNotExist:
            return None

