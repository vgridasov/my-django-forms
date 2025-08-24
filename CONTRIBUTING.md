# Руководство по участию в разработке

Спасибо за интерес к проекту "Система управления журналами"! 

## 🚀 Быстрый старт

### Предварительные требования
- Python 3.10+
- Git
- pip или poetry

### Установка для разработки

1. **Клонируйте репозиторий**
```bash
git clone https://github.com/vgridasov/my-django-forms.git
cd my-django-forms
```

2. **Создайте виртуальное окружение**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows
```

3. **Установите зависимости**
```bash
pip install -r requirements.txt
```

4. **Настройте переменные окружения**
```bash
cp env.example .env
# Отредактируйте .env файл под ваши нужды
```

5. **Примените миграции**
```bash
python manage.py migrate
```

6. **Создайте суперпользователя**
```bash
python manage.py createsuperuser
```

7. **Запустите сервер разработки**
```bash
python manage.py runserver
```

## 🔧 Рабочий процесс

### Структура веток
- `main` - стабильная версия для продакшена
- `develop` - основная ветка разработки
- `feature/название-функции` - ветки для новых функций
- `bugfix/описание-бага` - ветки для исправления ошибок
- `hotfix/критическое-исправление` - срочные исправления

### Создание новой функции

1. **Создайте ветку от develop**
```bash
git checkout develop
git pull origin develop
git checkout -b feature/название-функции
```

2. **Разрабатывайте и тестируйте**
```bash
# Вносите изменения
python manage.py test  # Запустите тесты
python manage.py check # Проверьте проект
```

3. **Коммитьте изменения**
```bash
git add .
git commit -m "feat: добавлена новая функция X"
```

4. **Отправьте ветку на GitHub**
```bash
git push origin feature/название-функции
```

5. **Создайте Pull Request**
- Перейдите на GitHub
- Создайте PR из вашей ветки в `develop`
- Опишите изменения
- Дождитесь code review

### Коммиты

Используйте [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` - новая функция
- `fix:` - исправление ошибки
- `docs:` - изменения в документации
- `style:` - форматирование кода
- `refactor:` - рефакторинг
- `test:` - добавление тестов
- `chore:` - обновление зависимостей, настройки

Примеры:
```bash
git commit -m "feat: добавлена экспорт в PDF"
git commit -m "fix: исправлена ошибка валидации email"
git commit -m "docs: обновлена инструкция по развертыванию"
```

## 🧪 Тестирование

### Запуск тестов
```bash
# Все тесты
python manage.py test

# Конкретное приложение
python manage.py test users

# Конкретный тест
python manage.py test users.tests.test_models.TestCustomUser
```

### Покрытие кода
```bash
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Создаст HTML отчет
```

## 📝 Документация

### Обновление документации
- `README.md` - основная информация о проекте
- `DEPLOYMENT.md` - инструкции по развертыванию
- `CHANGELOG.md` - история изменений
- `CONTRIBUTING.md` - это руководство

### Документирование кода
Используйте docstrings в стиле Google:

```python
def create_journal(name: str, description: str = "") -> Journal:
    """Создает новый журнал.
    
    Args:
        name: Название журнала
        description: Описание журнала (опционально)
        
    Returns:
        Созданный объект Journal
        
    Raises:
        ValidationError: Если название пустое
    """
    if not name.strip():
        raise ValidationError("Название журнала не может быть пустым")
    
    return Journal.objects.create(
        name=name.strip(),
        description=description.strip()
    )
```

## 🔍 Code Review

### Перед отправкой PR
- [ ] Код проходит все тесты
- [ ] Нет ошибок линтера
- [ ] Добавлены/обновлены тесты
- [ ] Обновлена документация
- [ ] Коммиты следуют конвенции

### При ревью кода
- Будьте конструктивными
- Объясняйте, почему предлагаете изменения
- Предлагайте альтернативные решения
- Отмечайте хорошие решения

## 🐛 Сообщение об ошибках

### Создание Issue
1. Проверьте, не создано ли уже похожее issue
2. Используйте шаблон issue
3. Опишите проблему подробно
4. Приложите логи и скриншоты
5. Укажите версию Django, Python, ОС

### Шаблон для бага
```markdown
## Описание бага
Краткое описание проблемы

## Шаги для воспроизведения
1. Перейдите на страницу X
2. Нажмите кнопку Y
3. Ошибка происходит в Z

## Ожидаемое поведение
Что должно происходить

## Фактическое поведение
Что происходит на самом деле

## Дополнительная информация
- Версия Django: X.X.X
- Версия Python: X.X.X
- ОС: X
- Браузер: X (если применимо)
```

## 📚 Полезные ресурсы

- [Django Documentation](https://docs.djangoproject.com/)
- [Django Best Practices](https://django-best-practices.readthedocs.io/)
- [Python Style Guide (PEP 8)](https://www.python.org/dev/peps/pep-0008/)
- [Git Flow](https://nvie.com/posts/a-successful-git-branching-model/)

## 🤝 Получение помощи

- Создайте issue для вопросов
- Обсудите в Discussions на GitHub
- Обратитесь к документации проекта

## 📄 Лицензия

Этот проект распространяется под лицензией MIT. См. файл [LICENSE](LICENSE) для подробностей.

---

**Спасибо за ваш вклад в проект!** 🎉
