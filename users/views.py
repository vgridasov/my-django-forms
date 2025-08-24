from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import UpdateView
from django.urls import reverse_lazy
from django.db.models import Q
from .forms import CustomUserCreationForm, CustomUserLoginForm, ProfileUpdateForm
from .models import CustomUser
from journals.models import Journal


def register_view(request):
    """Представление для регистрации пользователей"""
    if request.user.is_authenticated:
        return redirect('users:dashboard')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'user'  # По умолчанию обычный пользователь
            user.save()
            
            # Автоматически входим в систему
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно! Добро пожаловать в систему.')
            return redirect('users:dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    """Представление для входа пользователей"""
    if request.user.is_authenticated:
        return redirect('users:dashboard')
    
    if request.method == 'POST':
        form = CustomUserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {user.get_full_name_or_username()}!')
                return redirect('users:dashboard')
            else:
                messages.error(request, 'Неверное имя пользователя или пароль.')
    else:
        form = CustomUserLoginForm()
    
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    """Представление для выхода из системы"""
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы.')
    return redirect('users:login')


@login_required
def dashboard_view(request):
    """Представление личного кабинета пользователя"""
    user = request.user
    
    # Получаем журналы, доступные пользователю
    journals_can_fill = Journal.objects.filter(
        Q(users_can_fill=user) | Q(created_by=user),
        is_active=True
    ).distinct()
    
    journals_can_view = Journal.objects.filter(
        Q(users_can_view=user) | Q(created_by=user),
        is_active=True
    ).distinct()
    
    # Получаем последние записи пользователя
    recent_entries = user.created_entries.all()[:5]
    
    context = {
        'user': user,
        'journals_can_fill': journals_can_fill,
        'journals_can_view': journals_can_view,
        'recent_entries': recent_entries,
    }
    
    return render(request, 'users/dashboard.html', context)


@login_required
def profile_view(request):
    """Представление профиля пользователя"""
    return render(request, 'users/profile.html', {'user': request.user})


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Представление для редактирования профиля"""
    model = CustomUser
    form_class = ProfileUpdateForm
    template_name = 'users/profile_edit.html'
    success_url = reverse_lazy('users:profile')
    
    def get_object(self):
        return self.request.user
    
    def form_valid(self, form):
        messages.success(self.request, 'Профиль успешно обновлен!')
        return super().form_valid(form)


@login_required
def user_list_view(request):
    """Представление списка пользователей (только для администраторов)"""
    if not request.user.is_admin():
        messages.error(request, 'У вас нет прав для просмотра списка пользователей.')
        return redirect('users:dashboard')
    
    users = CustomUser.objects.filter(is_active=True).order_by('username')
    
    # Поиск по пользователям
    search_query = request.GET.get('search', '')
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(department__icontains=search_query)
        )
    
    # Фильтрация по роли
    role_filter = request.GET.get('role', '')
    if role_filter:
        users = users.filter(role=role_filter)
    
    context = {
        'users': users,
        'search_query': search_query,
        'role_filter': role_filter,
    }
    
    return render(request, 'users/user_list.html', context)


@login_required
def user_detail_view(request, user_id):
    """Представление детальной информации о пользователе"""
    if not request.user.is_admin():
        messages.error(request, 'У вас нет прав для просмотра информации о пользователях.')
        return redirect('users:dashboard')
    
    user = get_object_or_404(CustomUser, id=user_id, is_active=True)
    
    # Получаем журналы, созданные пользователем
    created_journals = user.created_journals.all()
    
    # Получаем записи пользователя
    user_entries = user.created_entries.all()[:10]
    
    context = {
        'viewed_user': user,
        'created_journals': created_journals,
        'user_entries': user_entries,
    }
    
    return render(request, 'users/user_detail.html', context)
