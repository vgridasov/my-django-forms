from django.urls import path
from . import views

app_name = 'journals'

urlpatterns = [
    # Список журналов
    path('', views.journal_list_view, name='journal_list'),
    
    # Детальная информация о журнале
    path('<int:journal_id>/', views.journal_detail_view, name='journal_detail'),
    
    # Создание и редактирование журналов
    path('create/', views.journal_create_view, name='journal_create'),
    path('<int:journal_id>/edit/', views.journal_edit_view, name='journal_edit'),
    path('<int:journal_id>/delete/', views.journal_delete_view, name='journal_delete'),
    
    # Записи в журналах
    path('<int:journal_id>/entry/create/', views.entry_create_view, name='entry_create'),
    path('entry/<int:entry_id>/', views.entry_detail_view, name='entry_detail'),
    
    # Экспорт данных
    path('<int:journal_id>/export/', views.export_entries_view, name='export_entries'),
]
