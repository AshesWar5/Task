# CLAUDE.md

Руководство для работы с этим репозиторием.

## Порядок работы

- Перед решением **любой** задачи сначала составить и показать план: что меняется, какие файлы, какие модели/миграции, открытые вопросы.
- К реализации переходить **только после явного одобрения плана** пользователем. Если в ходе реализации план приходится менять существенно — остановиться и согласовать изменения.

## О проекте

Telegram-бот на **aiogram 3**, который работает внутри **FastAPI**-приложения (HTTP/WebSocket-эндпоинты). Это **бот контроля времени и задач**: цели, дневной план, таймер, лестница напоминаний, очки и магазин наград. Данные хранятся **в собственной БД бота** через SQLAlchemy.

**Поведение бота с точки зрения пользователя** (сценарии, кнопки, статусы задач, штрафы, настройки по умолчанию) описано в [docs/UserFlow.md](docs/UserFlow.md). Перед реализацией любой пользовательской фичи читать его.

Бот называется **Tempo** (`@tempo_01_bot`). Каркас взят из бота платформы «Arkblade Income»; её фичи (игры, баланс, рефералы, обучение, регистрация через внешний сервер) удалены.

Модули `Logics/`:
- `Telegram`: бот, диспетчер, polling/webhook;
- `Welcome`: `/start` и онбординг (раздел 1 UserFlow). FSM `OnboardingStates` собирает часовой пояс, время подъёма и шаги лестницы, в конце вызывает `UserServerHandler.complete_onboarding`. Настроенному пользователю `/start` показывает меню;
- `User`:
  - `UserServerHandler`: `get_user(id_user)` и `complete_onboarding(...)`. В одном UoW создаёт пользователя с настройками, записывает бонус за онбординг в журнал очков и прибавляет его к балансу. Идемпотентен: если пользователь уже есть (в том числе при гонке параллельных нажатий), возвращает `False` и ничего не меняет;
  - `UserSettingsDefaults`: начальные значения настроек нового пользователя и системный бонус за онбординг. После онбординга значения живут в БД;
  - `UserRoleType`;
- `MenuMain`: `/menu` с reply-кнопками фич. Доступен только после онбординга, сбрасывает незаконченный FSM-диалог;
- `Goal`: цели (раздел 2 UserFlow).
  - `GoalServerHandler`: список, создание, переименование, архив и возврат. Названия активных целей одного пользователя не повторяются (сравнение без учёта регистра в Python: `lower()` SQLite не меняет кириллицу). Цель всегда ищется вместе с `id_user`, потому что `id_goal` приходит из callback;
  - `GoalHandler`: inline-список → карточка цели → действия. Ввод названия через FSM `GoalStates.name`. «📊 Статистика» пока отвечает заглушкой, считать её начнут вместе с таймером;
- `Task`: разовые задачи на сегодня (раздел 3 UserFlow, без шага «Повторять?» — он придёт с повторяющимися задачами).
  - `TaskServerHandler`: задачи дня по часовому поясу пользователя, поиск пересечений (статусы `planned` / `in_progress`), создание. При создании заново проверяет, что цель принадлежит пользователю и не в архиве;
  - `TaskHandler`: экран «📋 План» (задачи на сегодня, сгруппированы по целям, см. раздел 2 UserFlow) и FSM-диалог `TaskStates`: название → начало → длительность → [пересечение] → цель (шаг пропускается, если активных целей нет) → очки. Ответы копятся в FSM, задача пишется в БД в конце. Ответ кнопкой редактирует вопрос на месте, ответ текстом присылает следующий вопрос новым сообщением и снимает кнопки со старого. «⬅️ Назад» ведёт по словарю `__back_steps` (текущее состояние → предыдущий вопрос). Начало задачи — только сегодня по времени пользователя, не в прошлом;
- `BotCommand`: меню команд бота;
- `Notification`: `NotificationHandler.send_notification` — отправка сообщения пользователю по `id_user`, пригодится для напоминаний;
- `Keyboard`, `FiltersCommonBot`, `MiddlewaresCommon`, `FireEvent`, `Network`: общая инфраструктура.

Бэкап кода до удаления лежит в `_backup_before_cleanup.tar.gz`.

Требования к новому продукту:
- Ничего не хардкодить под конкретного пользователя. Время подъёма, часовой пояс, лимиты, шаги эскалации, стоимость в очках — это настройки пользователя в БД.
- Бот должен работать бесплатно. Сначала он запускается локально на Mac, потом переносится на сервер без изменений кода.

## Запуск

- Python 3.13 (`.venv`).
- Перед первым запуском скопировать `.env.example` в `.env` и вписать `BOT_TOKEN`.
- `python main.py`: запускает uvicorn (`TEST_LOCAL` — `localhost:8000`); режим задаётся переменной `server_service_mode` в [main.py](main.py).
- Зависимости перечислены в `requirements.txt` (UTF-8); установка: `pip install -r requirements.txt`.
- База данных — SQLite-файл `task.db` в корне проекта. Он создаётся и обновляется миграциями при старте (см. «База данных»). Ни PostgreSQL, ни Redis для запуска не нужны.
- **Redis выключен** (`DatabaseConfig.use_redis = False`). Вместо него работают:
  - `DatabaseLocalMemoryService` — реализация `IDatabaseLocalService` в памяти процесса (анти-флуд, pub/sub);
  - `MemoryStorage` для FSM.
  - Данные этих хранилищ теряются при перезапуске, поэтому запускать нужно один воркер.
  - Код Redis (`DatabaseLocalService`, `RedisStorage`) **не удалять**: он включается флагом для продакшена.
- **Апдейты приходят через polling** (`TelegramConfig.use_webhook = False`), поэтому ngrok и публичный адрес не нужны. Webhook-режим сохранён и включается флагом.
- Тестов и линтера в проекте нет.

## Архитектура

### Слои

| Папка | Назначение |
|---|---|
| `Infractructure/` (опечатка в названии намеренно сохранена, не переименовывать без запроса) | Базовые интерфейсы жизненного цикла, `Bind`, базовые классы Handler/Endpoint, конфиги, хелперы |
| `Services/` | Инфраструктурные сервисы: БД (`DataBase`: модели, репозитории, Unit of Work), локальное хранилище (`DatabaseLocalService` для Redis / `DatabaseLocalMemoryService`), логгер, JSON |
| `alembic/` | Миграции схемы БД (`versions/`) и `env.py` |
| `Logics/` | Фичи. Одна папка на одну фичу |

### Жизненный цикл объектов

Каждый компонент реализует интерфейсы из `Infractructure/`:
1. `__init__(...)` получает только **обязательные зависимости**: logger, api_config, database_factory, network, keyboard_factory.
2. `async build(**kwargs)` получает **дополнительные зависимости** и асинхронную подготовку: клавиатуры из фабрики, ссылки на другие хендлеры, конфигурационные строки.
3. `async initialize()` запускает работу: регистрирует роуты и хендлеры, подписывается на события.
4. `async disposable()` освобождает ресурсы и отписывается от событий.

### Bind: ручной DI-контейнер

`Bind` (из `Infractructure/Bind.py`) хранит объекты и по очереди вызывает у них `build` / `initialize` / `disposable`. kwargs для `build` передаются при регистрации: `self.add(obj, **kwargs_for_build)`.

Компоненты собираются в группы-наследники `Bind`: `DataBaseBind`, `ServiceBind`, `WebSocketBind`, `NetworkBind`, `HandlerBind`, `EndpointBind`. Весь граф зависимостей собирается вручную в [main.py](main.py). В `lifespan` FastAPI группы вызываются по порядку: `build()` → `initialize()` для всех. На остановке `disposable()` вызывается **в обратном порядке**: сначала эндпоинты останавливают polling, потом хендлеры закрывают сессию бота, и так далее до сервисов.

Новый компонент нужно:
1. Создать в соответствующем `*Bind`.
2. Зарегистрировать через `self.add(...)`.
3. Если нужно, пробросить его в `main.py` и в конструктор `EndpointBind`.

### Handler и Endpoint

Каждая фича делится на два класса:
- **Handler** содержит бизнес-логику и ответы пользователю.
  - `HandlerTelegramAbstract` — для бота: logger, api_config, `databaseFactory`, network, keyboard_factory.
  - `HandlerServerAbstract` — для серверной логики без Telegram.
  - Логирование через `self.debug/info/error/...`; префикс с именем класса добавляется автоматически.
- **Endpoint** только регистрирует маршруты в `initialize()` и вызывает методы хендлера. Сам хендлер приходит в `build(handler=...)`.
  - `EndpointTelegramAbstract` регистрирует в `aiogram` `Dispatcher`/`Router`: `self.router.message.register(handler.method, *filters)` и `self.router.callback_query.register(...)`.
  - `EndpointServerAbstract` регистрирует в FastAPI `APIRouter`: `self.router.add_api_route(...)`, `add_api_websocket_route(...)`.

Типичный состав папки фичи `Logics/<Feature>/`:
- `<Feature>Handler.py`, `<Feature>Endpoint.py`;
- `<Feature>Models.py`: enum-ы, `CallbackData`, dataclass/pydantic-модели;
- `<Feature>Keyboard.py`: наследник `KeyboardInline` или `KeyboardMarkup`;
- `<Feature>EventsResponses.py`: сетевые DTO, наследники `EventBaseNetwork` и `ResponseBaseNetwork`;
- `<Feature>ServerHandler.py`: если нужна серверная часть.

В небольших фичах Endpoint и FSM-состояния можно держать прямо в файле хендлера.

### Telegram

- `TelegramHandler` создаёт `Bot` (`parse_mode='HTML'`) и `Dispatcher`. FSM-хранилище — `MemoryStorage` или `RedisStorage`, в зависимости от `use_redis`. Он же регистрирует глобальные middleware и фильтры:
  - `AntiFloodMiddleware`: отдельные экземпляры и счётчики для сообщений (2 с) и callback-кнопок (1 с). Отброшенное событие молча игнорируется;
  - `DataForwardBotMiddleware`: кладёт в `data` значения `user_role`, `is_user_admin` и `user_id`, их можно принимать аргументами хендлера. Ролей в БД пока нет, поэтому у всех роль `UserRoleType.USER`;
  - фильтр «только приватные чаты».
- `TelegramEndpoint` выбирает способ получения апдейтов:
  - при `use_webhook = False` удаляет webhook и запускает `dp.start_polling` фоновой задачей, а в `disposable()` останавливает её;
  - при `use_webhook = True` ставит webhook `{url_server}/telegram/webhook/` и передаёт апдейты в `dp`.
- Команды задаются константами в `TelegramCommandConfig` (`Logics/Telegram/TelegramConfig.py`). Тексты кнопок задаются enum-ами в `Logics/Keyboard/KeyboardModels.py`:
  - `KeyboardMarkupCommandType` для reply-кнопок;
  - `KeyboardInlineCommandType` для inline-кнопок.
  - Хендлеры матчатся по `F.text == KeyboardMarkupCommandType.X.value`.
- Многошаговые диалоги строятся на `aiogram` FSM: `StatesGroup`, `state.set_state`, `state.update_data`, `state.clear`.
  - Хендлер текстового ввода в состоянии FSM исключает тексты reply-кнопок меню: `~F.text.in_(KeyboardMarkupCommandType.values())`. Иначе нажатие кнопки меню другой фичи посреди диалога попадёт в него как ввод.
  - Кнопки шагов диалога регистрируются с фильтром состояния. Последним регистрируется `outdated_button` на `<Feature>Callback.filter()` для кнопок старых сообщений.
- Многоуровневые inline-меню: в `CallbackData` есть поле `level`, хендлер `click_*_keyboard` выбирает функцию из словаря `levels[level]`. Клавиатура строит кнопки с `level ± 1` для «вперёд» и «назад». Образец (удалённый модуль Balance) есть в `_backup_before_cleanup.tar.gz`.
- Клавиатуры создаются через `KeyboardFactory.get(KeyboardVariantType.X)` и кешируются. Новая клавиатура требует нового значения в `KeyboardVariantType` и новой ветки в `KeyboardFactory`.
- Переиспользуемые фильтры лежат в `Logics/FiltersCommonBot/`: `SizeMessageFilter`, `EmailFilter`, `UserCheckRoleFilter`, `TextInListFilter` и другие. `UserOnboardedFilter(user_handler)` пропускает только пользователей, прошедших онбординг: его вешают на все хендлеры фич меню, ставят последним (после фильтров по тексту, callback и состоянию), потому что он делает запрос в БД. Фильтр сам отвечает пользователю при ошибке и возвращает `False`.

### События между компонентами

`FireEvent` (`Logics/FireEvent/FireEvent.py`) — асинхронный observer: `subscribe`, `unsubscribe`, `await send(**kwargs)`. Подписки между хендлерами настраиваются в `HandlerBind.initialize()`, отписки — в `HandlerBind.disposable()`.

### Сеть

- `INetworkController` (`NetworkController`) — единый фасад над HTTP (`HttpController`, httpx) и WebSocket.
- DTO — pydantic-модели:
  - `IEventNetwork` / `EventBaseNetwork`: запрос; `event_name` равен имени класса, есть поле `id_user`;
  - `IResponseNetwork` / `ResponseBaseNetwork`: ответ с полями `status: NetworkStatusType`, `error`, `event_name`.
- При ошибке сети HTTP-контроллер не бросает исключение, а возвращает ответ с `status=Error`. Вызывающий код **обязан проверить** `response.status`.
- WebSocket-рассылка между воркерами идёт через Redis pub/sub (`DatabaseLocalService.publish` / `subscribe_channel`).
- URL внешних API собираются в `ApiConfig`. Сейчас он пустой: внешних серверов у проекта нет.

### Конфигурация

Конфиги наследуются от `ConfigAbstract`:
- `initialize()` задаёт поля по умолчанию;
- `detect_data(server_service_mode)` заполняет значения в зависимости от `ServerServiceModeType` (`TEST_LOCAL`, `TEST_NETWORK`, `TEST_LIVE`, `LIVE`).

Сборка всех конфигов происходит в `Infractructure/Config.py::load_config`.

**Секреты и значения, зависящие от машины,** хранятся только в `.env` в корне проекта. Он не коммитится. Шаблон со всеми переменными — `.env.example`.
- `get_env()` в `Infractructure/Config.py` читает `.env` и переменные окружения процесса.
- `load_config` передаёт `env` в конфиги через kwargs: `detect_data(mode, env, ...)`.
- Обязательная переменная — `BOT_TOKEN`. Остальные (`WEBHOOK_URL`, `DB_*`, `REDIS_*`) нужны только при включении webhook, PostgreSQL или Redis.
- Значения секретов в код и в CLAUDE.md не писать.
- Новый секрет добавляется сразу в два места: читается через `env.str(...)` в `detect_data` и записывается пустым ключом в `.env.example`.

## База данных (SQLAlchemy)

**SQLAlchemy 2.0 (async)** + **Alembic**, паттерн **Repository + Unit of Work**. Gino удалён.

### Компоненты (`Services/DataBase/`)

- **`DatabaseConfig`**:
  - `use_sqlite = True`: файл `task.db` в корне проекта (`sqlite+aiosqlite`);
  - `use_sqlite = False`: PostgreSQL (`postgresql+asyncpg`) с параметрами из конфига;
  - готовая строка подключения — свойство `url`.
- **`DatabaseController`** владеет `AsyncEngine` и `async_sessionmaker` (`expire_on_commit=False`).
  - В `initialize()` создаёт их и **применяет миграции Alembic до `head`**.
  - Для SQLite включает `PRAGMA foreign_keys=ON`.
  - В `disposable()` закрывает engine.
- **`DatabaseModel`** — общий `DeclarativeBase` с `naming_convention` для ограничений; без неё Alembic не может менять таблицы SQLite.
  - Модели лежат в `Services/DataBase/Models/` и описываются через `Mapped[...]` / `mapped_column(...)`.
  - **Каждый модуль модели нужно импортировать в `Services/DataBase/Models/__init__.py`**, иначе Alembic её не увидит.
- **Репозитории** лежат в `Services/DataBase/Repositories/` и наследуют `RepositoryAbstract[TModel]` (`model = TModel`). Базовые методы: `get`, `add` (с flush, чтобы получить id), `delete`.
  - Репозиторий получает `AsyncSession` в конструкторе и **никогда не делает commit/rollback**.
  - Запросы пишутся в стиле SQLAlchemy 2.0: `select(...)`, `self.session.execute(...)`.
- **`UnitOfWork`** (`IUnitOfWork`) — одна сессия и одна транзакция.
  - Репозитории — типизированные атрибуты, они создаются в `__aenter__` с общей сессией: `self.tasks = TaskRepository(session)`.
  - Выход без исключения делает commit, исключение — rollback.
  - Один экземпляр используется для одного блока `async with`.
- **`DataBaseFactory.unit_of_work()`** (`IDatabaseFactory`) создаёт новый UoW. Хендлеры получают фабрику как `self.databaseFactory`.

### Модели

| Модель (таблица) | Атрибут UoW | Назначение |
|---|---|---|
| `UserModel` (`users`) | `uow.users` | Пользователь, прошедший онбординг. Ключ — Telegram `id_user`. Все настройки из раздела 11 UserFlow, `balance` |
| `PointsTransactionModel` (`points_transactions`) | `uow.points` | Журнал изменений баланса: `amount` (+ начисление, − штраф или покупка), `type` (`PointsTransactionType`) |
| `GoalModel` (`goals`) | `uow.goals` | Цель пользователя: `name` (до 64 символов), `is_archived`. Архивная цель не предлагается для новых задач, но её статистика сохраняется |
| `TaskModel` (`tasks`) | `uow.tasks` | Задача: `name` (до 128 символов), `start_at` (UTC), `duration`, `points`, `id_goal` (может быть пустым), `status` (`TaskStatus`, строкой, все статусы жизненного цикла из UserFlow). Конец задачи — свойство `end_at`. Связь `goal` с `lazy='raise'`: репозиторий загружает её через `selectinload` |

- `reminder_steps` в `UserModel` — JSON-список минут относительно начала задачи (`[-10, 0, 5, 15]`), отсортированный.
- `timezone` — IANA-имя (`Europe/Moscow`). Смещение без города хранится как `Etc/GMT±N`, знак в нём инвертирован: `Etc/GMT-5` — это UTC+5.
- Баланс меняется только вместе с записью в журнал, в одном UoW: `balance` — быстрый итог, журнал — источник для статистики и вечернего итога.
- `PointsTransactionType` хранится строкой (`native_enum=False`, `length=32`), поэтому новое значение enum не требует миграции.

### Правила работы с БД

- Любая работа с БД идёт только внутри `async with self.databaseFactory.unit_of_work() as uow:`, даже если там один запрос.
- SQL пишется только в репозиториях. Хендлеры вызывают методы репозиториев через `uow`.
- Бизнес-операции над несколькими таблицами («завершить задачу + начислить очки», «купить награду + списать очки») пишутся в серверном хендлере фичи (`<Feature>ServerHandler`, наследник `HandlerServerAbstract`), в одном UoW. Telegram-хендлер и планировщик вызывают этот метод, а не дублируют логику.
- UoW держится недолго. Его нельзя оставлять открытым, пока бот ждёт ответа пользователя: данные между шагами диалога хранятся в FSM.
- Объекты, загруженные в UoW, можно читать после его закрытия: загруженные поля сохраняются, потому что `expire_on_commit=False`. Ленивые связи (relationship) за пределами UoW не трогать: их нужно загрузить заранее (`selectinload`) или вынести нужное в DTO.
- Типы колонок — нативные типы SQLAlchemy: `JSON`, `Enum`, `Interval`, `Boolean`. Самописные `TypeDecorator` в `DataBaseEncoders/` остались от старого проекта, в новых моделях их не использовать.
- Дата и время — только `UtcDateTime` (`Services/DataBase/UtcDateTime.py`), не `DateTime(timezone=True)` напрямую:
  - SQLite возвращает `DateTime(timezone=True)` без tzinfo, а PostgreSQL — с ним. `UtcDateTime` всегда отдаёт aware-значение в UTC, поэтому его можно сравнивать с `datetime.now(UTC)`;
  - naive datetime при записи вызывает ошибку: местное время не попадёт в БД под видом UTC;
  - в схеме это обычный `DateTime(timezone=True)`, миграция не нужна. `render_item` в `alembic/env.py` пишет его в миграции как `sa.DateTime(timezone=True)`.

### Новая модель

1. Создать модель в `Services/DataBase/Models/<Name>Model.py` и импортировать её в `Models/__init__.py`.
2. Создать репозиторий в `Services/DataBase/Repositories/<Name>Repository.py`.
3. Добавить атрибут репозитория в `UnitOfWork.__aenter__` и объявить его в `IUnitOfWork`.
4. Сгенерировать миграцию и проверить её: `alembic revision --autogenerate -m "<описание>"`.
   - Alembic берёт базу режима из переменной окружения `SERVER_SERVICE_MODE` (по умолчанию `TEST_LOCAL`).
   - Файл миграции из `alembic/versions/` обязательно коммитится.
5. Отдельно применять миграцию не нужно: бот сам выполнит `upgrade head` при старте. Вручную это делается командой `alembic upgrade head`.

`alembic/env.py` при запуске из бота использует соединение `DatabaseController`, переданное через `config.attributes['connection']`, и не трогает настройки логирования. При запуске из CLI он сам создаёт engine по `DatabaseConfig.url`. Миграции генерируются с `render_as_batch=True` и `compare_type=True`.

## Конвенции кода

- Файлы и классы называются в PascalCase, по имени класса: `WelcomeHandler.py`. Исключение — `DataBaseEncoders/*_encoded.py`.
- Интерфейсы начинаются с `I` (`IDatabaseFactory`, `INetworkController`) и лежат рядом с реализацией.
- Приватные поля и методы пишутся через двойное подчёркивание: `self.__db_local`, `def __bind_bot_handlers`.
- Аннотации типов обязательны в сигнатурах. Union пишется как `X | None`.
- Тексты для пользователя на русском, с HTML-разметкой (`<b>`, `<i>`, `<u>`) и эмодзи.
- Текст, введённый пользователем (названия целей, задач, наград), перед вставкой в сообщение экранируется через `html.escape`: бот работает с `parse_mode='HTML'`. В тексте кнопок экранирование не нужно.
- Комментариев в коде мало; иногда встречается закомментированный старый код. Новый закомментированный код не добавлять.
- Опечатки в существующих именах (`Infractructure`, `TelegramHander.py`, `EvenrtBaseNetwork.py`) не исправлять попутно: это ломает импорты. Переименовывать только по отдельному запросу.

## Известные проблемы в существующем коде

- `DatabaseLocalService.subscribe_channel` и `unsubscribe_channel` проверяют `name_channel is not self.channels` вместо `not in`. Из-за неё список колбэков канала каждый раз пересоздаётся.
- `IResponseNetwork.is_success` вычисляется один раз при объявлении класса и всегда равен `True`. Проверять нужно `status`.
- `DictEncoded` возвращает класс `dict` вместо `{}` и сравнивает через `is ''`. Сериализация через `str()` + `ast.literal_eval` с заменой `:` на `/` ломает значения, в которых есть `:` или `/`.
- `LoggerService.critical` после записи в лог бросает исключение.
- `uvicorn.run('main:app', ...)` импортирует `main.py` второй раз, поэтому весь граф объектов (включая `Bot`) создаётся дважды; работает только экземпляр модуля `main`. Отсюда два сообщения `Starting bot` в логе.
- В `main.py` `database.database_local.disposable()` вызывается повторно после `database.disposable()`.

## Планировщик напоминаний (решение)

Требования: напоминания переживают перезапуск и выдерживают большое количество задач от разных пользователей.

APScheduler **не используется**: в 3.x `SQLAlchemyJobStore` синхронный (а проект на async-движке), а одно pickle-задание на каждое напоминание плохо масштабируется и неудобно связывается с задачами пользователя.

Схема:
- Таблица напоминаний (модель + репозиторий + UoW по общим правилам): `id_user`, ссылка на задачу, `fire_at` (UTC, `DateTime(timezone=True)`), `step` (шаг лестницы), `status` (`pending` / `sent` / `skipped` / `cancelled`). Индекс по `(status, fire_at)`.
- `ReminderServerHandler` (`HandlerServerAbstract`) в `initialize()` запускает фоновую `asyncio`-задачу, в `disposable()` останавливает её.
- Цикл раз в N секунд выбирает пачку наступивших `pending` (`LIMIT`), отправляет через `NotificationHandler` и обновляет запись: следующий шаг — новые `step`/`fire_at`, иначе `sent`.
- Всё состояние только в БД, в памяти процесса ничего нет — перезапуск ничего не теряет.
- Отправку притормаживать с учётом лимита Telegram (~30 сообщений/с на бота).
- При нескольких воркерах на PostgreSQL выборка через `SELECT … FOR UPDATE SKIP LOCKED`.

Пропущенные напоминания (бот был выключен):
- Старые шаги не отправляются пачкой: вычисляется шаг лестницы, актуальный на текущий момент, и отправляется одно напоминание этого шага.
- Если дедлайн или интервал задачи уже прошёл (опоздание больше порога), напоминание помечается `skipped` и не отправляется.
- Порог опоздания — настройка пользователя в БД со значением по умолчанию (например, 2 часа), не хардкод.
