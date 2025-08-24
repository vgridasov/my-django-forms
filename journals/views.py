from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy, reverse
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from django.core.paginator import Paginator
from django.utils import timezone
from django.forms import formset_factory
from import_export.formats import base_formats
from .models import Journal, FormField, JournalEntry, FieldValue
from .forms import JournalForm, FormFieldForm, JournalEntryForm, FormFieldFormSet
from users.models import CustomUser


class AdminRequiredMixin(UserPassesTestMixin):
    """Миксин для проверки прав администратора"""
    
    def test_func(self):
        return self.request.user.is_admin()


@login_required
def journal_list_view(request):
    """Представление списка журналов"""
    user = request.user
    
    if user.is_admin():
        # Администратор видит все журналы
        journals = Journal.objects.all()
    else:
        # Обычный пользователь видит только доступные ему журналы
        journals = Journal.objects.filter(
            Q(users_can_fill=user) | 
            Q(users_can_view=user) | 
            Q(created_by=user),
            is_active=True
        ).distinct()
    
    # Поиск по названию
    search_query = request.GET.get('search', '')
    if search_query:
        journals = journals.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    # Фильтрация по статусу
    status_filter = request.GET.get('status', '')
    if status_filter == 'active':
        journals = journals.filter(is_active=True)
    elif status_filter == 'inactive':
        journals = journals.filter(is_active=False)
    
    # Пагинация
    paginator = Paginator(journals, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
        'is_admin': user.is_admin(),
    }
    
    return render(request, 'journals/journal_list.html', context)


@login_required
def journal_detail_view(request, journal_id):
    """Представление детальной информации о журнале"""
    journal = get_object_or_404(Journal, id=journal_id)
    user = request.user
    
    # Проверяем права доступа
    if not (journal.can_user_view(user) or journal.can_user_fill(user) or user.is_admin()):
        messages.error(request, 'У вас нет прав для просмотра этого журнала.')
        return redirect('journals:journal_list')
    
    # Получаем поля журнала
    fields = journal.fields.all().order_by('order')
    
    # Получаем записи (только для просмотра)
    entries = journal.entries.all()
    
    # Поиск по записям
    search_query = request.GET.get('search', '')
    if search_query:
        entries = entries.filter(
            Q(created_by__username__icontains=search_query) |
            Q(created_by__first_name__icontains=search_query) |
            Q(created_by__last_name__icontains=search_query)
        )
    
    # Фильтрация по дате
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        entries = entries.filter(created_at__date__gte=date_from)
    if date_to:
        entries = entries.filter(created_at__date__lte=date_to)
    
    # Пагинация записей
    paginator = Paginator(entries, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'journal': journal,
        'fields': fields,
        'page_obj': page_obj,
        'search_query': search_query,
        'date_from': date_from,
        'date_to': date_to,
        'can_fill': journal.can_user_fill(user),
        'can_edit': user.is_admin() or journal.created_by == user,
    }
    
    return render(request, 'journals/journal_detail.html', context)


@login_required
def journal_create_view(request):
    """Представление создания нового журнала"""
    if not request.user.is_admin():
        messages.error(request, 'У вас нет прав для создания журналов.')
        return redirect('journals:journal_list')
    
    if request.method == 'POST':
        form = JournalForm(request.POST)
        if form.is_valid():
            journal = form.save(commit=False)
            journal.created_by = request.user
            journal.save()
            
            # Сохраняем связи many-to-many
            form.save_m2m()
            
            messages.success(request, f'Журнал "{journal.name}" успешно создан!')
            return redirect('journals:journal_detail', journal_id=journal.id)
    else:
        form = JournalForm()
    
    context = {
        'form': form,
        'title': 'Создание нового журнала',
    }
    
    return render(request, 'journals/journal_form.html', context)


@login_required
def journal_edit_view(request, journal_id):
    """Представление редактирования журнала"""
    journal = get_object_or_404(Journal, id=journal_id)
    user = request.user
    
    if not (user.is_admin() or journal.created_by == user):
        messages.error(request, 'У вас нет прав для редактирования этого журнала.')
        return redirect('journals:journal_detail', journal_id=journal.id)
    
    if request.method == 'POST':
        form = JournalForm(request.POST, instance=journal)
        if form.is_valid():
            form.save()
            messages.success(request, f'Журнал "{journal.name}" успешно обновлен!')
            return redirect('journals:journal_detail', journal_id=journal.id)
    else:
        form = JournalForm(instance=journal)
    
    context = {
        'form': form,
        'journal': journal,
        'title': f'Редактирование журнала "{journal.name}"',
    }
    
    return render(request, 'journals/journal_form.html', context)


@login_required
def journal_delete_view(request, journal_id):
    """Представление удаления журнала"""
    journal = get_object_or_404(Journal, id=journal_id)
    user = request.user
    
    if not (user.is_admin() or journal.created_by == user):
        messages.error(request, 'У вас нет прав для удаления этого журнала.')
        return redirect('journals:journal_detail', journal_id=journal.id)
    
    if request.method == 'POST':
        journal_name = journal.name
        journal.delete()
        messages.success(request, f'Журнал "{journal_name}" успешно удален!')
        return redirect('journals:journal_list')
    
    context = {
        'journal': journal,
    }
    
    return render(request, 'journals/journal_confirm_delete.html', context)


@login_required
def entry_create_view(request, journal_id):
    """Представление создания новой записи в журнале"""
    journal = get_object_or_404(Journal, id=journal_id)
    user = request.user
    
    if not journal.can_user_fill(user):
        messages.error(request, 'У вас нет прав для заполнения этого журнала.')
        return redirect('journals:journal_detail', journal_id=journal.id)
    
    if request.method == 'POST':
        form = JournalEntryForm(journal, request.POST, request.FILES)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.created_by = user
            entry.save()
            
            # Сохраняем значения полей
            form.save()
            
            messages.success(request, 'Запись успешно добавлена в журнал!')
            return redirect('journals:journal_detail', journal_id=journal.id)
    else:
        form = JournalEntryForm(journal)
    
    context = {
        'form': form,
        'journal': journal,
        'title': f'Добавление записи в журнал "{journal.name}"',
    }
    
    return render(request, 'journals/entry_form.html', context)


@login_required
def entry_detail_view(request, entry_id):
    """Представление детальной информации о записи"""
    entry = get_object_or_404(JournalEntry, id=entry_id)
    user = request.user
    
    # Проверяем права доступа
    if not (entry.journal.can_user_view(user) or user.is_admin()):
        messages.error(request, 'У вас нет прав для просмотра этой записи.')
        return redirect('journals:journal_detail', journal_id=entry.journal.id)
    
    # Получаем значения полей
    field_values = entry.field_values.all().select_related('field').order_by('field__order')
    
    context = {
        'entry': entry,
        'field_values': field_values,
        'journal': entry.journal,
    }
    
    return render(request, 'journals/entry_detail.html', context)


@login_required
def export_entries_view(request, journal_id):
    """Представление экспорта записей журнала"""
    journal = get_object_or_404(Journal, id=journal_id)
    user = request.user
    
    if not (journal.can_user_view(user) or user.is_admin()):
        messages.error(request, 'У вас нет прав для экспорта записей этого журнала.')
        return redirect('journals:journal_detail', journal_id=journal.id)
    
    format_type = request.GET.get('format', 'xlsx')
    
    if format_type == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{journal.name}_entries.csv"'
        
        # Создаем CSV
        import csv
        writer = csv.writer(response)
        
        # Заголовки
        fields = journal.fields.all().order_by('order')
        headers = ['Дата создания', 'Создатель'] + [field.name for field in fields]
        writer.writerow(headers)
        
        # Данные
        entries = journal.entries.all().select_related('created_by').prefetch_related('field_values__field')
        for entry in entries:
            row = [entry.created_at.strftime('%d.%m.%Y %H:%M'), entry.created_by.get_full_name_or_username()]
            
            for field in fields:
                try:
                    field_value = entry.field_values.get(field=field)
                    row.append(field_value.get_display_value())
                except FieldValue.DoesNotExist:
                    row.append('')
            
            writer.writerow(row)
        
        return response
    
    else:  # xlsx по умолчанию
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment
            
            wb = Workbook()
            ws = wb.active
            ws.title = journal.name[:31]  # Ограничение Excel
            
            # Заголовки
            fields = journal.fields.all().order_by('order')
            headers = ['Дата создания', 'Создатель'] + [field.name for field in fields]
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='center')
            
            # Данные
            entries = journal.entries.all().select_related('created_by').prefetch_related('field_values__field')
            for row, entry in enumerate(entries, 2):
                ws.cell(row=row, column=1, value=entry.created_at.strftime('%d.%m.%Y %H:%M'))
                ws.cell(row=row, column=2, value=entry.created_by.get_full_name_or_username())
                
                for col, field in enumerate(fields, 3):
                    try:
                        field_value = entry.field_values.get(field=field)
                        ws.cell(row=row, column=col, value=field_value.get_display_value())
                    except FieldValue.DoesNotExist:
                        ws.cell(row=row, column=col, value='')
            
            # Автоподбор ширины столбцов
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="{journal.name}_entries.xlsx"'
            wb.save(response)
            return response
            
        except ImportError:
            messages.error(request, 'Для экспорта в Excel необходимо установить openpyxl.')
            return redirect('journals:journal_detail', journal_id=journal.id)
