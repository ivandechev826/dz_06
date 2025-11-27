from django.contrib import admin
from .models import Employee, Skill, EmployeeImage

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'level']
    list_filter = ['level']
    search_fields = ['name']

@admin.register(EmployeeImage)
class EmployeeImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'image', 'uploaded_at']
    list_filter = ['uploaded_at']

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = [
        'first_name',
        'last_name',
        'gender',
        'table_number',
        'hire_date',
        'get_experience_days']
    list_filter = ['gender', 'hire_date']
    search_fields = ['first_name', 'last_name']
    filter_horizontal = ['skills', 'images']
    date_hierarchy = 'hire_date'

    def get_experience_days(self, obj):
        return f"{obj.get_experience_days()} дней"

    get_experience_days.short_description = 'Стаж'
