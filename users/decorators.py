"""
Декораторы для проверки прав пользователей
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def admin_required(view_func):
    """
    Декоратор для проверки прав администратора
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_admin():
            messages.error(request, 'У вас нет прав администратора для выполнения этого действия.')
            return redirect('users:dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def superuser_required(view_func):
    """
    Декоратор для проверки прав суперпользователя
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_superuser:
            messages.error(request, 'У вас нет прав суперпользователя для выполнения этого действия.')
            return redirect('users:dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def user_passes_test_or_403(test_func, message=None):
    """
    Декоратор для проверки произвольного условия с возвратом 403 ошибки
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if not test_func(request.user):
                if message:
                    messages.error(request, message)
                raise PermissionDenied
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def journal_access_required(permission_type='view'):
    """
    Декоратор для проверки прав доступа к журналу
    permission_type: 'view', 'fill', 'edit', 'delete'
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            from journals.models import Journal
            
            # Получаем journal_id из URL параметров
            journal_id = kwargs.get('journal_id')
            if not journal_id:
                messages.error(request, 'Не указан идентификатор журнала.')
                return redirect('journals:journal_list')
            
            try:
                journal = Journal.objects.get(id=journal_id)
            except Journal.DoesNotExist:
                messages.error(request, 'Журнал не найден.')
                return redirect('journals:journal_list')
            
            # Проверяем права в зависимости от типа
            if permission_type == 'view' and not journal.can_user_view(request.user):
                messages.error(request, 'У вас нет прав для просмотра этого журнала.')
                return redirect('journals:journal_list')
            elif permission_type == 'fill' and not journal.can_user_fill(request.user):
                messages.error(request, 'У вас нет прав для заполнения этого журнала.')
                return redirect('journals:journal_detail', journal_id=journal_id)
            elif permission_type == 'edit' and not journal.can_user_edit(request.user):
                messages.error(request, 'У вас нет прав для редактирования этого журнала.')
                return redirect('journals:journal_detail', journal_id=journal_id)
            elif permission_type == 'delete' and not journal.can_user_delete(request.user):
                messages.error(request, 'У вас нет прав для удаления этого журнала.')
                return redirect('journals:journal_detail', journal_id=journal_id)
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def entry_access_required(permission_type='view'):
    """
    Декоратор для проверки прав доступа к записи в журнале
    permission_type: 'view', 'edit', 'delete'
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            from journals.models import JournalEntry
            
            # Получаем entry_id из URL параметров
            entry_id = kwargs.get('entry_id')
            if not entry_id:
                messages.error(request, 'Не указан идентификатор записи.')
                return redirect('journals:journal_list')
            
            try:
                entry = JournalEntry.objects.get(id=entry_id)
            except JournalEntry.DoesNotExist:
                messages.error(request, 'Запись не найдена.')
                return redirect('journals:journal_list')
            
            # Проверяем права в зависимости от типа
            if permission_type == 'view' and not entry.journal.can_user_view(request.user):
                messages.error(request, 'У вас нет прав для просмотра этой записи.')
                return redirect('journals:journal_list')
            elif permission_type in ['edit', 'delete']:
                # Редактировать и удалять записи могут только их создатели или админы
                if not (entry.created_by == request.user or request.user.is_admin()):
                    messages.error(request, f'У вас нет прав для {permission_type == "edit" and "редактирования" or "удаления"} этой записи.')
                    return redirect('journals:entry_detail', entry_id=entry_id)
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
