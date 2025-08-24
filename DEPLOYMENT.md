# Инструкция по развертыванию в продакшн

Подробное руководство по развертыванию системы управления журналами на Linux-сервере.

## 🖥️ Требования к серверу

### Минимальные требования:
- **ОС**: Ubuntu 20.04 LTS или выше
- **RAM**: 2 GB
- **CPU**: 2 ядра
- **Диск**: 20 GB свободного места
- **Сеть**: Статический IP или домен

### Рекомендуемые требования:
- **ОС**: Ubuntu 22.04 LTS
- **RAM**: 4 GB
- **CPU**: 4 ядра
- **Диск**: 50 GB SSD
- **Сеть**: Домен с SSL сертификатом

## 🚀 Пошаговое развертывание

### Шаг 1: Подготовка сервера

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка необходимых пакетов
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    nginx \
    postgresql \
    postgresql-contrib \
    postgresql-client \
    git \
    curl \
    wget \
    unzip \
    build-essential \
    libpq-dev \
    supervisor \
    certbot \
    python3-certbot-nginx

# Проверка версий
python3 --version
nginx --version
psql --version
```

### Шаг 2: Настройка PostgreSQL

```bash
# Запуск PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Создание базы данных и пользователя
sudo -u postgres psql

# В PostgreSQL консоли:
CREATE DATABASE journal_db;
CREATE USER journal_user WITH PASSWORD 'your_secure_password_here';
ALTER ROLE journal_user SET client_encoding TO 'utf8';
ALTER ROLE journal_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE journal_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE journal_db TO journal_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO journal_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO journal_user;
\q

# Проверка подключения
psql -h localhost -U journal_user -d journal_db
```

### Шаг 3: Создание пользователя для приложения

```bash
# Создание пользователя
sudo adduser --system --group --shell /bin/bash journal_app
sudo usermod -aG sudo journal_app

# Создание директории для приложения
sudo mkdir -p /opt/journal_app
sudo chown journal_app:journal_app /opt/journal_app
```

### Шаг 4: Клонирование и настройка приложения

```bash
# Переключение на пользователя приложения
sudo su - journal_app

# Клонирование репозитория
cd /opt
git clone <your-repository-url> journal_app
cd journal_app

# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn psycopg2-binary

# Настройка переменных окружения
cp env.example .env
nano .env
```

Содержимое `.env` файла для продакшна:
```env
SECRET_KEY=your-very-secure-secret-key-here
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# База данных
DB_ENGINE=django.db.backends.postgresql
DB_NAME=journal_db
DB_USER=journal_user
DB_PASSWORD=your_secure_password_here
DB_HOST=localhost
DB_PORT=5432

# Статические и медиа файлы
STATIC_URL=/static/
MEDIA_URL=/media/
STATIC_ROOT=/opt/journal_app/staticfiles
MEDIA_ROOT=/opt/journal_app/media
```

### Шаг 5: Настройка Django

```bash
# Применение миграций
python manage.py makemigrations
python manage.py migrate

# Создание суперпользователя
python manage.py createsuperuser

# Сбор статических файлов
python manage.py collectstatic --noinput

# Проверка конфигурации
python manage.py check --deploy
```

### Шаг 6: Настройка Gunicorn

```bash
# Создание конфигурационного файла
sudo nano /etc/systemd/system/journal_app.service
```

Содержимое файла сервиса:
```ini
[Unit]
Description=Journal Management System
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=notify
User=journal_app
Group=journal_app
WorkingDirectory=/opt/journal_app
Environment="PATH=/opt/journal_app/venv/bin"
Environment="DJANGO_SETTINGS_MODULE=journal_project.settings"
ExecStart=/opt/journal_app/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/opt/journal_app/journal_app.sock \
    --access-logfile /var/log/journal_app/access.log \
    --error-logfile /var/log/journal_app/error.log \
    --log-level info \
    --timeout 120 \
    --keep-alive 2 \
    --max-requests 1000 \
    --max-requests-jitter 100 \
    journal_project.wsgi:application

ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

### Шаг 7: Настройка Supervisor (альтернатива systemd)

```bash
# Создание конфигурации supervisor
sudo nano /etc/supervisor/conf.d/journal_app.conf
```

Содержимое файла:
```ini
[program:journal_app]
command=/opt/journal_app/venv/bin/gunicorn --workers 3 --bind unix:/opt/journal_app/journal_app.sock journal_project.wsgi:application
directory=/opt/journal_app
user=journal_app
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/journal_app/supervisor.log
environment=DJANGO_SETTINGS_MODULE="journal_project.settings"
```

### Шаг 8: Настройка Nginx

```bash
# Создание конфигурации сайта
sudo nano /etc/nginx/sites-available/journal_app
```

Основная конфигурация:
```nginx
# HTTP -> HTTPS редирект
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    return 301 https://$server_name$request_uri;
}

# HTTPS конфигурация
server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;

    # SSL сертификаты
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    # SSL настройки
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # Безопасность
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # Логи
    access_log /var/log/nginx/journal_app_access.log;
    error_log /var/log/nginx/journal_app_error.log;

    # Статические файлы
    location /static/ {
        alias /opt/journal_app/staticfiles/;
        expires 1y;
        add_header Cache-Control "public, immutable";
        access_log off;
    }

    # Медиа файлы
    location /media/ {
        alias /opt/journal_app/media/;
        expires 1y;
        add_header Cache-Control "public";
        access_log off;
    }

    # Основное приложение
    location / {
        proxy_pass http://unix:/opt/journal_app/journal_app.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Gzip сжатие
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/json
        application/javascript
        application/xml+rss
        application/atom+xml
        image/svg+xml;
}
```

### Шаг 9: Настройка SSL с Let's Encrypt

```bash
# Получение SSL сертификата
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Автоматическое обновление сертификатов
sudo crontab -e

# Добавить строку:
0 12 * * * /usr/bin/certbot renew --quiet
```

### Шаг 10: Запуск сервисов

```bash
# Создание директорий для логов
sudo mkdir -p /var/log/journal_app
sudo chown journal_app:journal_app /var/log/journal_app

# Запуск systemd сервиса
sudo systemctl daemon-reload
sudo systemctl start journal_app
sudo systemctl enable journal_app

# Или для supervisor:
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start journal_app

# Активация Nginx конфигурации
sudo ln -s /etc/nginx/sites-available/journal_app /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
sudo systemctl enable nginx

# Проверка статуса
sudo systemctl status journal_app
sudo systemctl status nginx
sudo systemctl status postgresql
```

## 🔧 Дополнительные настройки

### Настройка брандмауэра

```bash
# Установка UFW
sudo apt install ufw

# Настройка правил
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 22

# Включение брандмауэра
sudo ufw enable
sudo ufw status
```

### Настройка резервного копирования

```bash
# Создание скрипта резервного копирования
sudo nano /opt/backup_journal.sh
```

Содержимое скрипта:
```bash
#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="journal_db"
DB_USER="journal_user"

# Создание директории для резервных копий
mkdir -p $BACKUP_DIR

# Резервное копирование базы данных
pg_dump -U $DB_USER -h localhost $DB_NAME > $BACKUP_DIR/db_backup_$DATE.sql

# Резервное копирование медиа файлов
tar -czf $BACKUP_DIR/media_backup_$DATE.tar.gz /opt/journal_app/media/

# Резервное копирование кода
tar -czf $BACKUP_DIR/code_backup_$DATE.tar.gz /opt/journal_app/ --exclude=venv --exclude=media --exclude=staticfiles

# Удаление старых резервных копий (старше 30 дней)
find $BACKUP_DIR -name "*.sql" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

```bash
# Делаем скрипт исполняемым
sudo chmod +x /opt/backup_journal.sh

# Добавляем в cron (ежедневно в 2:00)
sudo crontab -e
# Добавить строку:
0 2 * * * /opt/backup_journal.sh
```

### Настройка мониторинга

```bash
# Установка htop для мониторинга ресурсов
sudo apt install htop

# Установка logwatch для анализа логов
sudo apt install logwatch

# Настройка logwatch
sudo nano /etc/cron.daily/00logwatch
```

## 📊 Мониторинг и обслуживание

### Проверка логов

```bash
# Логи приложения
sudo tail -f /var/log/journal_app/error.log
sudo tail -f /var/log/journal_app/access.log

# Логи Nginx
sudo tail -f /var/log/nginx/journal_app_error.log
sudo tail -f /var/log/nginx/journal_app_access.log

# Логи PostgreSQL
sudo tail -f /var/log/postgresql/postgresql-*.log

# Системные логи
sudo journalctl -u journal_app -f
sudo journalctl -u nginx -f
```

### Проверка производительности

```bash
# Проверка использования ресурсов
htop
free -h
df -h

# Проверка сетевых соединений
sudo netstat -tlnp
sudo ss -tlnp

# Проверка процессов
ps aux | grep gunicorn
ps aux | grep nginx
```

### Обновление приложения

```bash
# Остановка сервиса
sudo systemctl stop journal_app

# Обновление кода
cd /opt/journal_app
git pull origin main

# Активация виртуального окружения
source venv/bin/activate

# Обновление зависимостей
pip install -r requirements.txt

# Применение миграций
python manage.py makemigrations
python manage.py migrate

# Сбор статических файлов
python manage.py collectstatic --noinput

# Перезапуск сервиса
sudo systemctl start journal_app

# Проверка статуса
sudo systemctl status journal_app
```

## 🚨 Устранение неполадок

### Частые проблемы

1. **Ошибка подключения к базе данных**
   ```bash
   # Проверка статуса PostgreSQL
   sudo systemctl status postgresql
   
   # Проверка подключения
   psql -U journal_user -d journal_db -h localhost
   ```

2. **Ошибка прав доступа к файлам**
   ```bash
   # Проверка прав
   ls -la /opt/journal_app/
   
   # Исправление прав
   sudo chown -R journal_app:journal_app /opt/journal_app/
   ```

3. **Ошибка Nginx**
   ```bash
   # Проверка конфигурации
   sudo nginx -t
   
   # Проверка статуса
   sudo systemctl status nginx
   ```

4. **Проблемы с SSL**
   ```bash
   # Проверка сертификатов
   sudo certbot certificates
   
   # Обновление сертификатов
   sudo certbot renew --dry-run
   ```

### Восстановление из резервной копии

```bash
# Восстановление базы данных
psql -U journal_user -d journal_db < /opt/backups/db_backup_YYYYMMDD_HHMM.sql

# Восстановление медиа файлов
tar -xzf /opt/backups/media_backup_YYYYMMDD_HHMM.tar.gz -C /

# Восстановление кода
tar -xzf /opt/backups/code_backup_YYYYMMDD_HHMM.tar.gz -C /
```

## 🔒 Безопасность

### Рекомендации по безопасности

1. **Регулярные обновления**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

2. **Мониторинг безопасности**
   ```bash
   # Установка fail2ban
   sudo apt install fail2ban
   
   # Настройка fail2ban
   sudo cp /etc/fail2ban/jail.conf /etc/fail2ban/jail.local
   sudo systemctl enable fail2ban
   sudo systemctl start fail2ban
   ```

3. **Регулярные резервные копии**
   - Автоматическое резервное копирование
   - Тестирование восстановления
   - Хранение копий в разных местах

4. **Мониторинг логов**
   - Регулярная проверка логов
   - Настройка алертов
   - Анализ подозрительной активности

## 📈 Масштабирование

### Горизонтальное масштабирование

1. **Балансировщик нагрузки**
   - HAProxy или Nginx
   - Несколько серверов приложений

2. **База данных**
   - Репликация PostgreSQL
   - Шардинг при необходимости

3. **Кэширование**
   - Redis для сессий
   - Memcached для кэша

### Вертикальное масштабирование

1. **Увеличение ресурсов сервера**
2. **Оптимизация настроек**
3. **Настройка пулов соединений**

---

**Примечание**: Эта инструкция предназначена для Ubuntu/Debian систем. Для других дистрибутивов Linux команды могут отличаться.
