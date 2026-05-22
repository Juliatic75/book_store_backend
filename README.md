Активировать проект:

* Windows (в PowerShell)
```shell
venv\Scripts\Activate.ps1
```

* macOS/Linux
```shell
source venv/bin/activate
```

Создать миграции:
```shell
python manage.py makemigrations
```

Мигрировать:
```shell
python manage.py migrate
```

Стартовать проект:
```shell
python manage.py runserver
```

Сохранить зависимости:
```shell
pip freeze > requirements.txt
```
