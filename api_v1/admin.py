from django.contrib import admin
from .models import User, Task, Categories


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """Администрирование пользователей."""
    list_display = ['id', 'name', 'birth_date']
    search_fields = ['name']


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """Администрирование задач."""
    list_display = ['id', 'name_task', 'get_categories', 'created_at']
    list_filter = ['user']
    search_fields = ['name_task', 'description']

    def get_categories(self, obj):
        """Отображает категории в виде строки."""
        return ", ".join([cat.name for cat in obj.categories.all()])
    get_categories.short_description = 'Categories'


@admin.register(Categories)
class CategoriesAdmin(admin.ModelAdmin):
    """Администрирование категорий."""
    list_display = ['id', 'name']
    search_fields = ['name']