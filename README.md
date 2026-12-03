# Инструкция по запуску

**Требования:**
- Python 3.12 или выше

### Шаги

1. **Создайте виртуальное окружение:**

   ```bash
   python -m venv venv
   ```

2. **Активируйте виртуальное окружение:**

   Windows:
   ```bash
   venv\Scripts\activate
   ```

   Linux / macOS:
   ```bash
   source venv/bin/activate
   ```

3. **Установите зависимости:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Создайте секретный ключ Django:**

   После установки зависимостей выполните команду:

   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

   Вставьте полученный ключ в файл `.env` в корне проекта одной строкой в формате `SECRET_KEY=<ключ>` — с именем переменной, знаком равенства, без кавычек и лишних пробелов, например:

   ```text
   SECRET_KEY=django-insecure-сгенерированный-ключ
   ```

   Проект читает `SECRET_KEY` из первой строки файла `.env`. Строка только с самим ключом, без префикса `SECRET_KEY=`, не подойдёт: тогда переменная не загрузится, `SECRET_KEY` останется пустым и сервер будет отвечать ошибкой 500 на всех страницах.

   Вместо копирования вручную можно создать `.env` сразу (кроссплатформенно, файл в UTF-8 без BOM):

   ```bash
   python -c "from pathlib import Path; from django.core.management.utils import get_random_secret_key; Path('.env').write_text('SECRET_KEY=' + get_random_secret_key() + '\n', encoding='utf-8')"
   ```

   Не публикуйте этот файл и не добавляйте его в Git.

5. **Создайте таблицы базы данных:**

   ```bash
   python manage.py migrate
   ```

6. **Загрузите демонстрационные мероприятия:**

   ```bash
   python manage.py loaddata main/fixtures/demo_events.json
   ```

   Фикстура добавляет три опубликованных мероприятия с будущими датами. Повторная загрузка обновляет эти записи.

7. **Создайте администратора:**

   ```bash
   python manage.py createsuperuser
   ```

   Следуйте подсказкам команды, чтобы задать имя пользователя, email и пароль.

8. **Запустите сервер:**

   ```bash
   python manage.py runserver
   ```

9. **Откройте сайт в браузере:**

   http://127.0.0.1:8000/

10. **Админка:**

    http://127.0.0.1:8000/admin/

    Данные для входа: используйте логин и пароль, указанные при создании администратора.
