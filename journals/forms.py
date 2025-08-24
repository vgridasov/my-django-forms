from django import forms
from django.contrib.auth import get_user_model
from .models import Journal, FormField, JournalEntry, FieldValue
import json

User = get_user_model()


class JournalForm(forms.ModelForm):
    """Форма для создания/редактирования журнала"""
    
    class Meta:
        model = Journal
        fields = ['name', 'description', 'users_can_fill', 'users_can_view']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название журнала'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание журнала'}),
            'users_can_fill': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'users_can_view': forms.SelectMultiple(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Показываем только активных пользователей
        self.fields['users_can_fill'].queryset = User.objects.filter(is_active=True)
        self.fields['users_can_view'].queryset = User.objects.filter(is_active=True)


class FormFieldForm(forms.ModelForm):
    """Форма для создания/редактирования поля формы"""
    
    class Meta:
        model = FormField
        fields = ['name', 'field_type', 'is_required', 'order', 'help_text', 'default_value', 'options']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название поля'}),
            'field_type': forms.Select(attrs={'class': 'form-control'}),
            'is_required': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'help_text': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Подсказка для пользователя'}),
            'default_value': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Значение по умолчанию'}),
            'options': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'JSON с опциями (для select полей)'}),
        }
    
    def clean_options(self):
        """Валидация JSON опций"""
        options = self.cleaned_data.get('options')
        if options:
            try:
                if isinstance(options, str):
                    json.loads(options)
                else:
                    json.dumps(options)
            except json.JSONDecodeError:
                raise forms.ValidationError('Поле "Опции" должно содержать валидный JSON')
        return options


class FormFieldFormSet(forms.BaseInlineFormSet):
    """FormSet для полей формы"""
    
    def clean(self):
        """Валидация всего набора полей"""
        super().clean()
        
        # Проверяем уникальность имен полей
        names = []
        for form in self.forms:
            if form.cleaned_data and not form.cleaned_data.get('DELETE'):
                name = form.cleaned_data.get('name')
                if name in names:
                    raise forms.ValidationError(f'Поле с именем "{name}" уже существует')
                names.append(name)


class JournalEntryForm(forms.ModelForm):
    """Форма для создания записи в журнале"""
    
    class Meta:
        model = JournalEntry
        fields = []  # Поля будут добавляться динамически
    
    def __init__(self, journal, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.journal = journal
        
        # Динамически добавляем поля на основе полей журнала
        for field in journal.fields.all().order_by('order'):
            field_name = f'field_{field.id}'
            
            if field.field_type == 'text':
                widget = forms.TextInput(attrs={'class': 'form-control', 'placeholder': field.help_text or field.name})
            elif field.field_type == 'number':
                widget = forms.NumberInput(attrs={'class': 'form-control', 'placeholder': field.help_text or field.name})
            elif field.field_type == 'date':
                widget = forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
            elif field.field_type == 'datetime':
                widget = forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'})
            elif field.field_type == 'email':
                widget = forms.EmailInput(attrs={'class': 'form-control', 'placeholder': field.help_text or field.name})
            elif field.field_type == 'phone':
                widget = forms.TextInput(attrs={'class': 'form-control', 'placeholder': field.help_text or field.name})
            elif field.field_type == 'select':
                choices = field.get_options_list()
                widget = forms.Select(attrs={'class': 'form-control'})
                self.fields[field_name] = forms.ChoiceField(
                    choices=[('', 'Выберите...')] + [(choice, choice) for choice in choices],
                    required=field.is_required,
                    widget=widget,
                    label=field.name,
                    help_text=field.help_text
                )
                continue
            elif field.field_type == 'checkbox':
                widget = forms.CheckboxInput(attrs={'class': 'form-check-input'})
            elif field.field_type == 'textarea':
                widget = forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': field.help_text or field.name})
            elif field.field_type == 'file':
                widget = forms.FileInput(attrs={'class': 'form-control'})
            else:
                widget = forms.TextInput(attrs={'class': 'form-control'})
            
            # Создаем поле
            if field.field_type == 'checkbox':
                self.fields[field_name] = forms.BooleanField(
                    required=field.is_required,
                    widget=widget,
                    label=field.name,
                    help_text=field.help_text
                )
            elif field.field_type == 'file':
                self.fields[field_name] = forms.FileField(
                    required=field.is_required,
                    widget=widget,
                    label=field.name,
                    help_text=field.help_text
                )
            else:
                self.fields[field_name] = forms.CharField(
                    required=field.is_required,
                    widget=widget,
                    label=field.name,
                    help_text=field.help_text
                )
            
            # Устанавливаем значение по умолчанию
            if field.default_value:
                self.fields[field_name].initial = field.default_value
    
    def save(self, commit=True):
        """Сохранение записи с значениями полей"""
        entry = super().save(commit=False)
        entry.journal = self.journal
        
        if commit:
            entry.save()
            
            # Сохраняем значения полей
            for field in self.journal.fields.all():
                field_name = f'field_{field.id}'
                if field_name in self.cleaned_data:
                    value = self.cleaned_data[field_name]
                    
                    # Обработка специальных типов полей
                    if field.field_type == 'checkbox':
                        value = 'true' if value else 'false'
                    elif field.field_type == 'date' and value:
                        value = value.strftime('%Y-%m-%d')
                    elif field.field_type == 'datetime' and value:
                        value = value.strftime('%Y-%m-%dT%H:%M')
                    
                    # Создаем или обновляем значение поля
                    field_value, created = FieldValue.objects.get_or_create(
                        entry=entry,
                        field=field,
                        defaults={'value': str(value) if value is not None else ''}
                    )
                    
                    if not created:
                        field_value.value = str(value) if value is not None else ''
                        field_value.save()
        
        return entry
