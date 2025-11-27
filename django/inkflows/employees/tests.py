from django.test import TestCase, Client
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from .models import Employee, Skill, EmployeeImage
class IndexPageTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.skill1 = Skill.objects.create(name='Python', level='middle')
        self.skill2 = Skill.objects.create(name='Django', level='junior')

        for i in range(5):
            employee = Employee.objects.create(
                first_name=f'Иван{i}',
                last_name=f'Иванов{i}',
                gender='M',
                table_number=i + 1,
                hire_date=timezone.now().date() - timedelta(days=i))
            employee.skills.add(self.skill1)
    def test_index_page_status_code(self):
        response = self.client.get(reverse('employees:index'))
        self.assertEqual(response.status_code, 200)

    def test_index_page_template(self):
        response = self.client.get(reverse('employees:index'))
        self.assertTemplateUsed(response, 'employees/index.html')

    def test_index_page_context_total_employees(self):
        response = self.client.get(reverse('employees:index'))
        self.assertIn('total_employees', response.context)
        self.assertEqual(response.context['total_employees'], 5)

    def test_index_page_context_latest_employees(self):
        response = self.client.get(reverse('employees:index'))
        self.assertIn('employees', response.context)
        self.assertEqual(len(response.context['employees']), 4)

    def test_index_page_shows_correct_employees(self):
        response = self.client.get(reverse('employees:index'))
        employees = response.context['employees']
        self.assertEqual(employees[0].first_name, 'Иван0')
        self.assertEqual(employees[3].first_name, 'Иван3')


class EmployeeListPageTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.skill = Skill.objects.create(name='Python', level='middle')

        for i in range(15):
            employee = Employee.objects.create(first_name=f'Сотрудник{i}',last_name=f'Тестовый{i}',gender='M',table_number=i + 1,hire_date=timezone.now().date())
            employee.skills.add(self.skill)

    def test_employee_list_page_status_code(self):
        response = self.client.get(reverse('employees:employee_list'))
        self.assertEqual(response.status_code, 200)

    def test_employee_list_page_template(self):
        response = self.client.get(reverse('employees:employee_list'))
        self.assertTemplateUsed(response, 'employees/employee_list.html')

    def test_employee_list_pagination(self):
        response = self.client.get(reverse('employees:employee_list'))
        self.assertIn('page_obj', response.context)
        self.assertEqual(len(response.context['page_obj']), 10)

    def test_employee_list_second_page(self):
        url = reverse('employees:employee_list') + '?page=2'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['page_obj']), 5)

    def test_employee_list_context_has_page_obj(self):
        response = self.client.get(reverse('employees:employee_list'))
        self.assertIn('page_obj', response.context)


class EmployeeDetailPageTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.skill = Skill.objects.create(name='Python', level='senior')
        self.employee = Employee.objects.create(first_name='Петр',last_name='Петров',gender='M',table_number=10,hire_date=timezone.now().date() - timedelta(days=100))
        self.employee.skills.add(self.skill)

    def test_employee_detail_page_status_code(self):
        url = reverse('employees:employee_detail', args=[self.employee.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_employee_detail_page_template(self):
        url = reverse('employees:employee_detail', args=[self.employee.pk])
        response = self.client.get(url)
        self.assertTemplateUsed(response, 'employees/employee_detail.html')

    def test_employee_detail_page_context(self):
        url = reverse('employees:employee_detail', args=[self.employee.pk])
        response = self.client.get(url)
        self.assertIn('employee', response.context)
        self.assertEqual(response.context['employee'].first_name, 'Петр')

    def test_employee_detail_page_not_found(self):
        url = reverse('employees:employee_detail', args=[9999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_employee_detail_shows_all_info(self):
        url = reverse('employees:employee_detail', args=[self.employee.pk])
        response = self.client.get(url)
        content = response.content.decode('utf-8')
        self.assertIn('Петр', content)
        self.assertIn('Петров', content)
        self.assertIn('Мужской', content)
        self.assertIn('10', content)
        self.assertIn('Python', content)


class ValidatorTests(TestCase):
    def setUp(self):
        self.dev_skill = Skill.objects.create(name='Разработка',level='middle')
        self.test_skill = Skill.objects.create(name='Тестирование',level='middle')
        self.design_skill = Skill.objects.create(name='Дизайн',level='junior')
        self.developer = Employee.objects.create(first_name='Алексей',last_name='Разработчиков',gender='M',table_number=5,hire_date=timezone.now().date())
        self.developer.skills.add(self.dev_skill)

    def test_validator_prevents_tester_next_to_developer(self):
        tester = Employee.objects.create(first_name='Мария',last_name='Тестировщикова',gender='F',table_number=6,hire_date=timezone.now().date())
        tester.skills.add(self.test_skill)
        with self.assertRaises(ValidationError):
            tester.clean()

    def test_validator_allows_designer_next_to_developer(self):
        designer = Employee.objects.create(first_name='Ольга',last_name='Дизайнерова',gender='F',table_number=6,hire_date=timezone.now().date())
        designer.skills.add(self.design_skill)
        try:
            designer.clean()
        except ValidationError:
            self.fail("Валидатор не должен выбрасывать ошибку")

    def test_validator_prevents_developer_next_to_tester(self):
        tester = Employee.objects.create(first_name='Сергей',last_name='Тестеров',gender='M',table_number=10,hire_date=timezone.now().date())
        tester.skills.add(self.test_skill)
        developer2 = Employee.objects.create(first_name='Дмитрий',last_name='Кодеров',gender='M',table_number=11,hire_date=timezone.now().date())
        developer2.skills.add(self.dev_skill)
        with self.assertRaises(ValidationError):
            developer2.clean()

    def test_validator_allows_non_adjacent_tables(self):
        tester = Employee.objects.create(first_name='Анна',last_name='Тестова',gender='F',table_number=8,hire_date=timezone.now().date())
        tester.skills.add(self.test_skill)
        try:
            tester.clean()
        except ValidationError:
            self.fail("Валидатор не должен выбрасывать ошибку")

class ModelTests(TestCase):
    def setUp(self):
        self.skill = Skill.objects.create(name='Python', level='middle')
        self.employee = Employee.objects.create(first_name='Иван',last_name='Иванов',gender='M',table_number=1,hire_date=timezone.now().date() - timedelta(days=365))
        self.employee.skills.add(self.skill)

    def test_employee_str_method(self):
        self.assertEqual(str(self.employee), 'Иван Иванов')

    def test_skill_str_method(self):
        self.assertEqual(str(self.skill), 'Python (Middle)')

    def test_get_experience_days_method(self):
        experience = self.employee.get_experience_days()
        self.assertGreaterEqual(experience, 365)

    def test_get_first_image_method_no_images(self):
        first_image = self.employee.get_first_image()
        self.assertIsNone(first_image)

