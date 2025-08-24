"""
Middleware для дополнительной защиты и контроля доступа
"""

from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse
from django.utils.deprecation import MiddlewareMixin
import logging

logger = logging.getLogger(__name__)


class SecurityMiddleware(MiddlewareMixin):
    """
    Middleware для дополнительных проверок безопасности
    """
    
    # URL-пути, которые требуют прав администратора
    ADMIN_REQUIRED_PATHS = [
        '/journals/create/',
        '/users/users/',
    ]
    
    # URL-пути, которые доступны только авторизованным пользователям
    AUTH_REQUIRED_PATHS = [
        '/journals/',
        '/users/dashboard/',
        '/users/profile/',
    ]
    
    def process_request(self, request):
        """
        Обрабатывает запрос перед передачей в view
        """
        path = request.path
        user = request.user
        
        # Логирование попыток доступа к критическим разделам
        if any(path.startswith(admin_path) for admin_path in self.ADMIN_REQUIRED_PATHS):
            if user.is_authenticated:
                logger.info(f"Admin access attempt: user={user.username}, path={path}, is_admin={user.is_admin()}")
            else:
                logger.warning(f"Unauthorized admin access attempt: path={path}, ip={self.get_client_ip(request)}")
        
        # Проверка блокировки пользователя
        if user.is_authenticated and not user.is_active:
            messages.error(request, 'Ваш аккаунт заблокирован. Обратитесь к администратору.')
            return redirect('users:login')
        
        return None
    
    def process_response(self, request, response):
        """
        Обрабатывает ответ после обработки view
        """
        # Добавляем дополнительные заголовки безопасности
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        return response
    
    def get_client_ip(self, request):
        """
        Получает IP-адрес клиента
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class SessionSecurityMiddleware(MiddlewareMixin):
    """
    Middleware для дополнительной безопасности сессий
    """
    
    def process_request(self, request):
        """
        Проверяет безопасность сессии
        """
        if request.user.is_authenticated:
            # Проверяем IP-адрес сессии (опционально, может быть проблематично для мобильных пользователей)
            # current_ip = self.get_client_ip(request)
            # session_ip = request.session.get('ip_address')
            # if session_ip and session_ip != current_ip:
            #     logger.warning(f"Session IP mismatch: user={request.user.username}, session_ip={session_ip}, current_ip={current_ip}")
            #     request.session.flush()
            #     return redirect('users:login')
            
            # Сохраняем IP-адрес в сессии
            request.session['ip_address'] = self.get_client_ip(request)
            
            # Проверяем время последней активности
            import time
            current_time = time.time()
            last_activity = request.session.get('last_activity', current_time)
            
            # Если прошло больше часа бездействия, очищаем сессию
            if current_time - last_activity > 3600:  # 1 час
                request.session.flush()
                messages.info(request, 'Ваша сессия истекла. Пожалуйста, войдите снова.')
                return redirect('users:login')
            
            # Обновляем время последней активности
            request.session['last_activity'] = current_time
        
        return None
    
    def get_client_ip(self, request):
        """
        Получает IP-адрес клиента
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
