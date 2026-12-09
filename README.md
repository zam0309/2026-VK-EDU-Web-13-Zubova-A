# AskPupkin. ДЗ 5

добавила поиск по заголовкам и тексту вопросов. подсказки появляются после короткой паузы при вводе. популярные теги и лучшие участники берутся из Redis. их пересчитывает Celery Beat.

новые ответы появляются у читателей первой страницы без перезагрузки. на остальных страницах показано уведомление. автор вопроса получает письмо со ссылкой на ответ.

## как запустить через Docker

скопируйте `.env.example` в `.env.docker`. укажите свой `SECRET_KEY`, пароль PostgreSQL и два разных случайных значения для `CENTRIFUGO_HTTP_API_KEY` и `CENTRIFUGO_CLIENT_TOKEN_HMAC_SECRET_KEY`. для каждого значения используйте не менее 32 символов.

```powershell
docker compose up --build
```

откройте [сайт](http://localhost:8000/) и [почту MailDev](http://localhost:1080/). после регистрации откройте один вопрос в двух вкладках и отправьте ответ в одной из них. проверьте появление карточки во второй вкладке и письмо в MailDev.

## как открыть в PyCharm

откройте папку проекта и выберите интерпретатор Python 3.13 из `venv`. если окружения ещё нет, создайте его в PyCharm. для запуска через `runserver` скопируйте `.env.example` в `.env.local`, поставьте `DEBUG=True` и укажите параметры запущенных PostgreSQL, Redis, SMTP и Centrifugo. из терминала PyCharm выполните команды.

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

для запущенных отдельно сервисов запустите в двух терминалах `celery -A application worker -l info --pool=solo` и `celery -A application beat -l info`. В Docker Compose они запускаются автоматически.

## данные и страницы

добавьте примеры по математике командой `python manage.py fill_db 20`. если сайт запущен через Docker, выполните `docker compose exec web python manage.py fill_db 20`. чтобы сразу увидеть новые теги и участников, выполните `docker compose exec worker celery -A application call questions.tasks.tags` и ту же команду с `questions.tasks.members`.

новые вопросы открываются на `/`, популярные на `/hot/`, вопросы по тегу на `/tag/<tag>/`, ответы на `/question/<id>/`. форма вопроса находится на `/ask/`, вход на `/login/`, регистрация на `/signup/`, настройки на `/profile/`, админка на `/admin/`.
