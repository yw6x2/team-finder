#!/usr/bin/env python
"""
Запустите этот скрипт после первого запуска миграций:
    docker compose exec web python create_fixtures.py
Или локально:
    python create_fixtures.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'team_finder.settings')
django.setup()

from django.contrib.auth.hashers import make_password
from apps.users.models import CustomUser
from apps.projects.models import Project

# Создаём суперпользователя
admin, _ = CustomUser.objects.get_or_create(email='admin@example.com', defaults={
    'username': 'admin@example.com',
    'first_name': 'Админ',
    'last_name': 'Системный',
    'is_staff': True,
    'is_superuser': True,
    'bio': 'Администратор системы.',
    'phone': '+7 900 000 0001',
    'github': 'https://github.com/admin',
})
admin.set_password('admin123')
admin.save()

# Пользователи
users_data = [
    {'email': 'ivan@example.com', 'first_name': 'Иван', 'last_name': 'Петров',
     'bio': 'Full-stack разработчик, люблю Python и React.', 'phone': '+7 900 111 2233',
     'github': 'https://github.com/ivanpetrov', 'password': 'testpass123'},
    {'email': 'maria@example.com', 'first_name': 'Мария', 'last_name': 'Сидорова',
     'bio': 'UI/UX дизайнер и фронтенд разработчик.', 'phone': '+7 900 222 3344',
     'github': 'https://github.com/mariasidorova', 'password': 'testpass123'},
    {'email': 'alex@example.com', 'first_name': 'Алексей', 'last_name': 'Козлов',
     'bio': 'DevOps инженер, специализируюсь на Kubernetes и CI/CD.', 'phone': '+7 900 333 4455',
     'github': 'https://github.com/alexkozlov', 'password': 'testpass123'},
]

created_users = {}
for ud in users_data:
    password = ud.pop('password')
    user, _ = CustomUser.objects.get_or_create(email=ud['email'], defaults={
        'username': ud['email'], **ud
    })
    user.set_password(password)
    user.save()
    created_users[ud['email']] = user

ivan = created_users['ivan@example.com']
maria = created_users['maria@example.com']
alex = created_users['alex@example.com']

# Проекты
projects_data = [
    {'author': ivan, 'title': 'Платформа для онлайн-обучения',
     'description': 'Разрабатываем платформу для онлайн-курсов с видеолекциями, тестами и сертификатами. Нужны backend-разработчики на Django и frontend на React.',
     'members': [maria]},
    {'author': ivan, 'title': 'Мобильное приложение для трекинга привычек',
     'description': 'Приложение для формирования полезных привычек с геймификацией. Ищем разработчиков React Native и дизайнеров.',
     'members': []},
    {'author': maria, 'title': 'Дизайн-система для стартапов',
     'description': 'Создаём открытую дизайн-систему с готовыми компонентами для Figma и кодом для React.',
     'members': [ivan]},
    {'author': alex, 'title': 'Инструмент мониторинга микросервисов',
     'description': 'Open-source инструмент для мониторинга микросервисных архитектур. Стек: Go, Prometheus, Grafana.',
     'members': []},
    {'author': maria, 'title': 'Маркетплейс цифровых иллюстраций',
     'description': 'Платформа для продажи и покупки цифровых иллюстраций. Завершённый проект.',
     'status': 'done', 'members': [ivan, alex]},
]

for pd in projects_data:
    members = pd.pop('members')
    status = pd.pop('status', 'active')
    project, _ = Project.objects.get_or_create(title=pd['title'], defaults={**pd, 'status': status})
    for m in members:
        project.members.add(m)

print("✅ Тестовые данные созданы!")
print("Пользователи:")
print("  admin@example.com / admin123  (суперпользователь)")
print("  ivan@example.com / testpass123")
print("  maria@example.com / testpass123")
print("  alex@example.com / testpass123")
