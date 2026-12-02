# Blog — Django-блог

Самостоятельная работа 2: проект `blog`, приложения `blogs` (публикации) и `users` (регистрация, вход, выход).
Django 5.2, SQLite, `django-bootstrap4`.

## Возможности
- Все посетители читают публикации (новые первыми).
- Авторизованные пользователи создают публикации; автор назначается автоматически.
- Редактировать запись может только её автор (чужая запись и несуществующий ID → 404).
- Регистрация с автоматическим входом, вход, выход через POST-форму.
- Админка: список, автор, дата, поиск по заголовку и тексту, фильтры по дате и автору.

## Страницы
| URL | Доступ |
|---|---|
| `/` | всем |
| `/posts/<id>/` | всем |
| `/posts/new/` | после входа |
| `/posts/<id>/edit/` | только автору |
| `/users/login/`, `/users/register/` | всем |
| `/users/logout/` | только POST |
| `/admin/` | суперпользователь |

## Локальный запуск
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Тесты: `python manage.py check && python manage.py test`

## Развёртывание на сервере (Docker Compose)
1. Создайте проект на сервере: `newproject ivanov-blog` (команда выдаст каталог и порты; нужен первый порт диапазона).
2. Загрузите код: `cd ~/projects/ivanov-blog && git init -q && git remote add origin <URL репозитория> && git pull origin HEAD`.
3. Добавьте переменные в уже существующий `.env` (пример — `.env.example`); существующие строки не удаляйте:

   | Переменная | Назначение |
   |---|---|
   | `DJANGO_SECRET_KEY` | секретный ключ Django (длинная случайная строка) |
   | `DJANGO_DEBUG` | `False` на сервере |
   | `DJANGO_ALLOWED_HOSTS` | допустимые хосты через запятую |
   | `DJANGO_CSRF_TRUSTED_ORIGINS` | например `http://192.168.1.11:20010` (с портом) |
   | `DJANGO_USE_HTTPS` | `False` для доступа по IP, `True` за HTTPS-шлюзом |
   | `SQLITE_PATH` | путь к базе, `/app/data/db.sqlite3` (Docker volume) |
   | `APP_BIND_IP` | `0.0.0.0` |
   | `APP_PORT` | первый порт из диапазона проекта |

4. Запустите: `docker compose up -d --build`
5. Создайте администратора: `docker compose exec web python manage.py createsuperuser`
6. Откройте `http://<IP-сервера>:<APP_PORT>/`.

Обновление: `git pull origin HEAD && docker compose up -d --build`. База хранится в Docker volume и сохраняется между перезапусками.
