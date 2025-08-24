# Система управления журналами

Веб-приложение для создания и управления формами журналов с разграничением прав доступа пользователей.

## 🚀 Основные возможности

### Для администраторов:
- Создание и редактирование журналов (форм)
- Настройка полей формы с различными типами данных
- Управление правами доступа пользователей
- Просмотр всех записей и экспорт данных

### Для пользователей:
- Заполнение доступных журналов
- Просмотр внесенных записей
- Личный кабинет с доступными журналами

## 🛠 Технологии

- **Backend**: Django 5.2+
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **База данных**: SQLite (разработка), PostgreSQL (продакшн)
- **Дополнительно**: Django Crispy Forms, Django Import-Export

## 📋 Требования

- Python 3.10+
- Django 5.2+
- pip

## 🚀 Установка и запуск

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd MyDjangoForms
```

### 2. Создание виртуального окружения
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения
```bash
cp env.example .env
# Отредактируйте .env файл, указав необходимые параметры
```

### 5. Применение миграций
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Создание суперпользователя
```bash
python manage.py createsuperuser
```

### 7. Запуск сервера разработки
```bash
python manage.py runserver
```

Приложение будет доступно по адресу: http://127.0.0.1:8000/

## 📁 Структура проекта

```
MyDjangoForms/
├── journal_project/          # Основной проект Django
│   ├── settings.py          # Настройки проекта
│   ├── urls.py              # Главные URL маршруты
│   └── wsgi.py              # WSGI конфигурация
├── users/                    # Приложение пользователей
│   ├── models.py            # Модели пользователей
│   ├── views.py             # Представления
│   ├── forms.py             # Формы
│   ├── admin.py             # Админка
│   └── urls.py              # URL маршруты
├── journals/                 # Приложение журналов
│   ├── models.py            # Модели журналов
│   ├── views.py             # Представления
│   ├── forms.py             # Формы
│   ├── admin.py             # Админка
│   └── urls.py              # URL маршруты
├── templates/                # HTML шаблоны
│   ├── base/                # Базовые шаблоны
│   ├── users/               # Шаблоны пользователей
│   └── journals/            # Шаблоны журналов
├── static/                   # Статические файлы
│   ├── css/                 # CSS стили
│   ├── js/                  # JavaScript
│   └── images/              # Изображения
├── media/                    # Загруженные файлы
├── requirements.txt          # Зависимости Python
├── env.example              # Пример переменных окружения
├── .gitignore               # Git игнорируемые файлы
└── README.md                # Документация
```

## 🔐 Модели данных

### CustomUser (Пользователь)
- Основная информация (имя, фамилия, email)
- Роль (администратор/пользователь)
- Отдел и должность
- Права доступа к журналам

### Journal (Журнал)
- Название и описание
- Создатель журнала
- Пользователи с правами заполнения/просмотра
- Связанные поля формы

### FormField (Поле формы)
- Название и тип поля
- Обязательность и порядок
- Дополнительные параметры (опции для select)

### JournalEntry (Запись в журнале)
- Связь с журналом
- Создатель записи
- Дата создания/обновления

### FieldValue (Значение поля)
- Значение конкретного поля записи
- Поддержка файловых загрузок

## 🌐 URL маршруты

### Пользователи (`/users/`)
- `/register/` - Регистрация
- `/login/` - Вход в систему
- `/logout/` - Выход
- `/dashboard/` - Личный кабинет
- `/profile/` - Профиль пользователя
- `/users/` - Список пользователей (админы)

### Журналы (`/journals/`)
- `/` - Список журналов
- `/create/` - Создание журнала
- `/<id>/` - Детальная информация
- `/<id>/edit/` - Редактирование
- `/<id>/delete/` - Удаление
- `/<id>/entry/create/` - Создание записи
- `/<id>/export/` - Экспорт данных

## 🔧 Настройка

### Переменные окружения (.env)
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# База данных
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

# Для PostgreSQL
# DB_ENGINE=django.db.backends.postgresql
# DB_NAME=journal_db
# DB_USER=journal_user
# DB_PASSWORD=your_password
# DB_HOST=localhost
# DB_PORT=5432
```

### Настройка PostgreSQL
1. Установите PostgreSQL
2. Создайте базу данных и пользователя
3. Обновите переменные окружения
4. Установите драйвер: `pip install psycopg2-binary`

## 📊 Администрирование

### Создание первого администратора
```bash
python manage.py createsuperuser
```

### Доступ к админке
- URL: `/admin/`
- Используйте созданные учетные данные

### Основные действия в админке:
1. **Пользователи**: Управление пользователями, ролями
2. **Журналы**: Создание и настройка журналов
3. **Поля форм**: Настройка полей для каждого журнала
4. **Записи**: Просмотр и управление записями

## 🚀 Развертывание в продакшн

### 1. Подготовка сервера
```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка необходимых пакетов
sudo apt install python3 python3-pip python3-venv nginx postgresql postgresql-contrib
```

### 2. Настройка PostgreSQL
```bash
sudo -u postgres psql
CREATE DATABASE journal_db;
CREATE USER journal_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE journal_db TO journal_user;
\q
```

### 3. Настройка приложения
```bash
# Клонирование и настройка
git clone <repository-url>
cd MyDjangoForms
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Настройка переменных окружения
cp env.example .env
# Отредактируйте .env для продакшна

# Применение миграций
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic

# Создание суперпользователя
python manage.py createsuperuser
```

### 4. Настройка Gunicorn
```bash
pip install gunicorn

# Создание systemd сервиса
sudo nano /etc/systemd/system/journal_app.service
```

Содержимое файла сервиса:
```ini
[Unit]
Description=Journal Management System
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/MyDjangoForms
Environment="PATH=/path/to/MyDjangoForms/venv/bin"
ExecStart=/path/to/MyDjangoForms/venv/bin/gunicorn --workers 3 --bind unix:/path/to/MyDjangoForms/journal_app.sock journal_project.wsgi:application

[Install]
WantedBy=multi-user.target
```

### 5. Настройка Nginx
```bash
sudo nano /etc/nginx/sites-available/journal_app
```

Конфигурация Nginx:
```nginx
server {
    listen 80;
    server_name your_domain.com;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        root /path/to/MyDjangoForms;
    }
    
    location /media/ {
        root /path/to/MyDjangoForms;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/path/to/MyDjangoForms/journal_app.sock;
    }
}
```

### 6. Запуск сервисов
```bash
sudo systemctl start journal_app
sudo systemctl enable journal_app
sudo ln -s /etc/nginx/sites-available/journal_app /etc/nginx/sites-enabled
sudo systemctl restart nginx
```

## 🧪 Тестирование

### Запуск тестов
```bash
python manage.py test
```

### Запуск с покрытием
```bash
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html
```

## 📝 Разработка

### Добавление новых типов полей
1. Обновите `FIELD_TYPES` в `journals/models.py`
2. Добавьте соответствующие виджеты в `journals/forms.py`
3. Обновите шаблоны при необходимости

### Создание новых представлений
1. Добавьте функцию в `views.py`
2. Создайте URL маршрут в `urls.py`
3. Создайте соответствующий шаблон

### Кастомизация админки
1. Обновите `admin.py` файл
2. Добавьте новые поля в `list_display`
3. Настройте фильтры и поиск

## 🤝 Вклад в проект

1. Форкните репозиторий
2. Создайте ветку для новой функции
3. Внесите изменения
4. Создайте Pull Request

## 📄 Лицензия

Этот проект распространяется под лицензией MIT. См. файл `LICENSE` для подробностей.

## 🆘 Поддержка

Если у вас возникли вопросы или проблемы:

1. Проверьте документацию
2. Создайте Issue в репозитории
3. Обратитесь к администратору системы

## 🔄 Обновления

### Обновление зависимостей
```bash
pip install --upgrade -r requirements.txt
```

### Обновление Django
```bash
pip install --upgrade django
python manage.py check --deploy
```

### Применение миграций после обновления
```bash
python manage.py makemigrations
python manage.py migrate
```

---

**Версия**: 1.0.0  
**Последнее обновление**: 2024  
**Автор**: Система управления журналами
