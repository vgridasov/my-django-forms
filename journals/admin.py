from django.contrib import admin
from django.utils.html import format_html
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import Journal, FormField, JournalEntry, FieldValue


class FormFieldInline(admin.TabularInline):
    """Инлайн для полей формы"""
    model = FormField
    extra = 1
    fields = ('name', 'field_type', 'is_required', 'order', 'help_text', 'default_value')


class FieldValueInline(admin.TabularInline):
    """Инлайн для значений полей"""
    model = FieldValue
    extra = 0
    readonly_fields = ('field',)
    fields = ('field', 'value', 'file')


@admin.register(Journal)
class JournalAdmin(admin.ModelAdmin):
    """Админка для журналов"""
    
    list_display = ('name', 'created_by', 'fields_count', 'entries_count', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at', 'created_by')
    search_fields = ('name', 'description', 'created_by__username', 'created_by__first_name', 'created_by__last_name')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'description', 'is_active')
        }),
        ('Права доступа', {
            'fields': ('users_can_fill', 'users_can_view')
        }),
        ('Системная информация', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    inlines = [FormFieldInline]
    
    def fields_count(self, obj):
        """Количество полей"""
        return obj.get_fields_count()
    fields_count.short_description = 'Полей'
    
    def entries_count(self, obj):
        """Количество записей"""
        return obj.get_entries_count()
    entries_count.short_description = 'Записей'
    
    def save_model(self, request, obj, form, change):
        """Автоматически устанавливаем создателя при создании"""
        if not change:  # Если это создание нового объекта
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(FormField)
class FormFieldAdmin(admin.ModelAdmin):
    """Админка для полей формы"""
    
    list_display = ('name', 'journal', 'field_type', 'is_required', 'order')
    list_filter = ('field_type', 'is_required', 'journal')
    search_fields = ('name', 'journal__name')
    ordering = ('journal', 'order', 'name')
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('journal', 'name', 'field_type', 'is_required', 'order')
        }),
        ('Дополнительные параметры', {
            'fields': ('help_text', 'default_value', 'options'),
            'classes': ('collapse',)
        }),
    )


class JournalEntryResource(resources.ModelResource):
    """Ресурс для импорта/экспорта записей"""
    
    class Meta:
        model = JournalEntry
        fields = ('id', 'journal__name', 'created_by__username', 'created_by__first_name', 'created_by__last_name', 'created_at')
        export_order = fields


@admin.register(JournalEntry)
class JournalEntryAdmin(ImportExportModelAdmin):
    """Админка для записей в журнале"""
    
    resource_class = JournalEntryResource
    
    list_display = ('journal', 'created_by', 'created_at', 'fields_values_preview')
    list_filter = ('journal', 'created_at', 'created_by')
    search_fields = ('journal__name', 'created_by__username', 'created_by__first_name', 'created_by__last_name')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
    inlines = [FieldValueInline]
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('journal', 'created_by')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def fields_values_preview(self, obj):
        """Предварительный просмотр значений полей"""
        values = obj.field_values.all()[:3]  # Показываем первые 3 поля
        if values:
            preview = ', '.join([f"{v.field.name}: {v.value[:20]}..." if len(v.value) > 20 else f"{v.field.name}: {v.value}" for v in values])
            return format_html('<span title="{}">{}</span>', preview, preview[:50] + '...' if len(preview) > 50 else preview)
        return 'Нет данных'
    fields_values_preview.short_description = 'Значения полей'


@admin.register(FieldValue)
class FieldValueAdmin(admin.ModelAdmin):
    """Админка для значений полей"""
    
    list_display = ('entry', 'field', 'value_preview', 'file')
    list_filter = ('field__field_type', 'field__journal')
    search_fields = ('entry__journal__name', 'field__name', 'value')
    ordering = ('entry', 'field__order')
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('entry', 'field')
        }),
        ('Значение', {
            'fields': ('value', 'file')
        }),
    )
    
    def value_preview(self, obj):
        """Предварительный просмотр значения"""
        if obj.value:
            return obj.value[:50] + '...' if len(obj.value) > 50 else obj.value
        return 'Нет значения'
    value_preview.short_description = 'Значение'
