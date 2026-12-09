# AskPupkin. ДЗ 5 и 6

добавила поиск по заголовкам и тексту вопросов. подсказки появляются после короткой паузы при вводе. популярные теги и лучшие участники берутся из Redis. их пересчитывает Celery Beat.

новые ответы появляются у читателей первой страницы без перезагрузки. на остальных страницах показано уведомление. автор вопроса получает письмо со ссылкой на ответ.

в ДЗ 6 настроила Gunicorn с двумя воркерами и Nginx для сайта, статики и аватаров. отдельное WSGI-приложение на порту 8081 показывает GET и POST параметры. для сравнения скорости добавила тестовые страницы и пять запусков Apache Benchmark.

## как запустить через Docker

установите Docker Desktop с поддержкой WSL 2. скопируйте `.env.example` в `.env.docker`. поставьте `DEBUG=False`, укажите свой `SECRET_KEY`, пароль PostgreSQL и два разных случайных значения длиной от 32 символов для `CENTRIFUGO_HTTP_API_KEY` и `CENTRIFUGO_CLIENT_TOKEN_HMAC_SECRET_KEY`.

```powershell
docker compose up --build
```

откройте [сайт](http://localhost:8000/) и [почту MailDev](http://localhost:1080/). после регистрации откройте один вопрос в двух вкладках и отправьте ответ в одной из них. проверьте появление карточки во второй вкладке и письмо в MailDev.

## как проверить серверы

откройте [статическую страницу](http://localhost/sample.html), [страницу через Gunicorn](http://localhost:18080/sample.html) и [отдельное WSGI-приложение](http://localhost:8081/?name=Alena). для POST отправьте данные как обычная форма.

```powershell
curl.exe -d "answer=42&tag=math&tag=geometry" "http://localhost:8081/?name=Alena"
curl.exe -I http://localhost/bench/cache/
curl.exe -I http://localhost/bench/cache/
docker compose run --rm -T bench > benchmark.txt
```

для кэшируемой страницы повторный запрос должен вернуть `X-Cache: HIT`. скрипт прогревает кеш и делает по 1000 запросов с 10 параллельными соединениями в каждом сценарии.

## результаты замеров

замеры сделаны 9 декабря 2026 года в Docker Desktop на WSL 2. размер ответа во всех пяти сценариях составил 785 байт, все запросы прошли успешно. полный вывод Apache Benchmark находится в [benchmark.txt](benchmark.txt).

| сценарий | запросов в секунду |
|---|---:|
| статика через Nginx | 7 051,84 |
| статика напрямую через Gunicorn | 157,22 |
| динамическая страница напрямую через Gunicorn | 3 344,10 |
| динамическая страница через Nginx без кеша | 2 893,74 |
| динамическая страница через Nginx с кешем | 15 947,69 |

статика через Nginx отдавалась в 2,11 раза быстрее, чем динамическая страница через Gunicorn. кеш Nginx повысил скорость проксируемой страницы в 5,51 раза. файлы проекта были подключены из Windows через bind mount.

## как открыть в PyCharm

откройте папку проекта и выберите интерпретатор Python 3.13 из `venv`. если окружения ещё нет, создайте его в PyCharm. для запуска через `runserver` скопируйте `.env.example` в `.env.local`, поставьте `DEBUG=True` и укажите параметры запущенных PostgreSQL, Redis, SMTP и Centrifugo. из терминала PyCharm выполните команды.

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

для запущенных отдельно сервисов запустите в двух терминалах `celery -A application worker -l info --pool=solo` и `celery -A application beat -l info`. В Docker Compose они запускаются автоматически.

если сайт запущен через Docker, редактируйте файлы в той же папке в PyCharm. после изменений в коде выполните `docker compose restart web worker beat`.

## данные и страницы

добавьте примеры по математике командой `python manage.py fill_db 20`. если сайт запущен через Docker, выполните `docker compose exec web python manage.py fill_db 20`. чтобы сразу увидеть новые теги и участников, выполните `docker compose exec worker celery -A application call questions.tasks.tags` и ту же команду с `questions.tasks.members`.

новые вопросы открываются на `/`, популярные на `/hot/`, вопросы по тегу на `/tag/<tag>/`, ответы на `/question/<id>/`. форма вопроса находится на `/ask/`, вход на `/login/`, регистрация на `/signup/`, настройки на `/profile/`, админка на `/admin/`.
