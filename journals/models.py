from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone
import json

User = get_user_model()


class Journal(models.Model):
    """Модель журнала (формы)"""
    
    name = models.CharField(max_length=200, verbose_name='Название журнала')
    description = models.TextField(blank=True, verbose_name='Описание')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    
    # Пользователи с правами
    created_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='created_journals',
        verbose_name='Создатель'
    )
    users_can_fill = models.ManyToManyField(
        User, 
        related_name='journals_can_fill',
        verbose_name='Пользователи с правом заполнения',
        blank=True
    )
    users_can_view = models.ManyToManyField(
        User, 
        related_name='journals_can_view',
        verbose_name='Пользователи с правом просмотра',
        blank=True
    )
    
    class Meta:
        verbose_name = 'Журнал'
        verbose_name_plural = 'Журналы'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def get_fields_count(self):
        """Возвращает количество полей в журнале"""
        return self.fields.count()
    
    def get_entries_count(self):
        """Возвращает количество записей в журнале"""
        return self.entries.count()
    
    def can_user_fill(self, user):
        """Проверяет, может ли пользователь заполнять журнал"""
        if not user.is_authenticated:
            return False
        return (user in self.users_can_fill.all() or 
                user == self.created_by or 
                user.is_admin())
    
    def can_user_view(self, user):
        """Проверяет, может ли пользователь просматривать журнал"""
        if not user.is_authenticated:
            return False
        return (user in self.users_can_view.all() or 
                user in self.users_can_fill.all() or
                user == self.created_by or 
                user.is_admin())
    
    def can_user_edit(self, user):
        """Проверяет, может ли пользователь редактировать журнал"""
        if not user.is_authenticated:
            return False
        return user == self.created_by or user.is_admin()
    
    def can_user_delete(self, user):
        """Проверяет, может ли пользователь удалять журнал"""
        if not user.is_authenticated:
            return False
        return user == self.created_by or user.is_admin()


class FormField(models.Model):
    """Модель поля формы"""
    
    FIELD_TYPES = [
        ('text', 'Текст'),
        ('number', 'Число'),
        ('date', 'Дата'),
        ('datetime', 'Дата и время'),
        ('email', 'Email'),
        ('phone', 'Телефон'),
        ('select', 'Выпадающий список'),
        ('checkbox', 'Чекбокс'),
        ('textarea', 'Многострочный текст'),
        ('file', 'Файл'),
    ]
    
    journal = models.ForeignKey(
        Journal, 
        on_delete=models.CASCADE, 
        related_name='fields',
        verbose_name='Журнал'
    )
    name = models.CharField(max_length=100, verbose_name='Название поля')
    field_type = models.CharField(
        max_length=20, 
        choices=FIELD_TYPES, 
        verbose_name='Тип поля'
    )
    is_required = models.BooleanField(default=True, verbose_name='Обязательное')
    order = models.PositiveIntegerField(default=0, verbose_name='Порядок')
    
    # Дополнительные параметры для разных типов полей
    options = models.JSONField(
        blank=True, 
        null=True, 
        verbose_name='Опции поля',
        help_text='JSON с дополнительными параметрами (например, варианты для select)'
    )
    help_text = models.CharField(
        max_length=200, 
        blank=True, 
        verbose_name='Подсказка'
    )
    default_value = models.TextField(
        blank=True, 
        verbose_name='Значение по умолчанию'
    )
    
    class Meta:
        verbose_name = 'Поле формы'
        verbose_name_plural = 'Поля формы'
        ordering = ['order', 'name']
        unique_together = ['journal', 'name']
    
    def __str__(self):
        return f"{self.journal.name} - {self.name}"
    
    def clean(self):
        """Валидация поля"""
        if self.field_type == 'select' and not self.options:
            raise ValidationError('Для поля типа "Выпадающий список" необходимо указать варианты')
        
        if self.options:
            try:
                if isinstance(self.options, str):
                    json.loads(self.options)
            except json.JSONDecodeError:
                raise ValidationError('Поле "Опции" должно содержать валидный JSON')
    
    def get_options_list(self):
        """Возвращает список опций для select поля"""
        if self.field_type == 'select' and self.options:
            if isinstance(self.options, str):
                try:
                    return json.loads(self.options)
                except json.JSONDecodeError:
                    return []
            return self.options
        return []


class JournalEntry(models.Model):
    """Модель записи в журнале"""
    
    journal = models.ForeignKey(
        Journal, 
        on_delete=models.CASCADE, 
        related_name='entries',
        verbose_name='Журнал'
    )
    created_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='created_entries',
        verbose_name='Создатель записи'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Запись в журнале'
        verbose_name_plural = 'Записи в журнале'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.journal.name} - {self.created_by.get_full_name_or_username()} - {self.created_at.strftime('%d.%m.%Y %H:%M')}"


class FieldValue(models.Model):
    """Модель значения поля записи"""
    
    entry = models.ForeignKey(
        JournalEntry, 
        on_delete=models.CASCADE, 
        related_name='field_values',
        verbose_name='Запись'
    )
    field = models.ForeignKey(
        FormField, 
        on_delete=models.CASCADE, 
        related_name='values',
        verbose_name='Поле'
    )
    value = models.TextField(blank=True, verbose_name='Значение')
    file = models.FileField(
        upload_to='journal_files/', 
        blank=True, 
        null=True, 
        verbose_name='Файл'
    )
    
    class Meta:
        verbose_name = 'Значение поля'
        verbose_name_plural = 'Значения полей'
        unique_together = ['entry', 'field']
    
    def __str__(self):
        return f"{self.entry} - {self.field.name}: {self.value}"
    
    def get_display_value(self):
        """Возвращает отображаемое значение поля"""
        if self.field.field_type == 'checkbox':
            return 'Да' if self.value == 'true' else 'Нет'
        elif self.field.field_type == 'date':
            try:
                return timezone.datetime.strptime(self.value, '%Y-%m-%d').strftime('%d.%m.%Y')
            except:
                return self.value
        elif self.field.field_type == 'datetime':
            try:
                return timezone.datetime.strptime(self.value, '%Y-%m-%dT%H:%M').strftime('%d.%m.%Y %H:%M')
            except:
                return self.value
        return self.value
