from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser
from .forms import CustomUserCreationForm, CustomUserChangeForm


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Админка для кастомной модели пользователя"""
    
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    
    # Поля для отображения в списке
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'department', 'position', 'is_active', 'date_joined')
    list_filter = ('role', 'department', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'department')
    ordering = ('username',)
    
    # Поля для редактирования
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Личная информация', {'fields': ('first_name', 'last_name', 'email', 'phone')}),
        ('Рабочая информация', {'fields': ('department', 'position', 'role')}),
        ('Разрешения', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Важные даты', {'fields': ('last_login', 'date_joined')}),
    )
    
    # Поля для добавления нового пользователя
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'first_name', 'last_name', 'phone', 'department', 'position', 'role'),
        }),
    )
    
    # Действия
    actions = ['activate_users', 'deactivate_users', 'make_admin', 'make_user']
    
    def activate_users(self, request, queryset):
        """Активировать выбранных пользователей"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'Активировано {updated} пользователей.')
    activate_users.short_description = "Активировать выбранных пользователей"
    
    def deactivate_users(self, request, queryset):
        """Деактивировать выбранных пользователей"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'Деактивировано {updated} пользователей.')
    deactivate_users.short_description = "Деактивировать выбранных пользователей"
    
    def make_admin(self, request, queryset):
        """Сделать выбранных пользователей администраторами"""
        updated = queryset.update(role='admin')
        self.message_user(request, f'{updated} пользователей назначены администраторами.')
    make_admin.short_description = "Назначить администраторами"
    
    def make_user(self, request, queryset):
        """Сделать выбранных пользователей обычными пользователями"""
        updated = queryset.update(role='user')
        self.message_user(request, f'{updated} пользователей назначены обычными пользователями.')
    make_user.short_description = "Назначить обычными пользователями"
