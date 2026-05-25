# Library API

API для управления пользователями, задачами и категориями. Проект выполнен в рамках учебного задания по созданию REST API с использованием Django REST Framework (DRF).

## МОДУЛЬ 1

Реализует базовые модели данных для хранения пользователей, задач и категорий.

### Структура:

User – модель пользователя
- Атрибуты: id (авто), name (строка, max 255), birth_date (дата), password (строка, max 120)
- Метод: __str__() – возвращает name

Categories – модель категории для задач
- Атрибуты: id (авто), name (строка, уникальное, max 100)
- Связи: tasks – обратная связь с моделью Task (ManyToMany)
- Метод: __str__() – возвращает name

Task – модель задачи
- Атрибуты: id (авто), name_task (строка, max 100), description (текст, необязательный), created_at (дата и время, auto_now_add)
- Связи: user (ForeignKey к User, on_delete=CASCADE, related_name='tasks'), categories (ManyToMany к Categories, related_name='tasks')
- Метод: __str__() – возвращает name_task

Особенности:
- Модель User используется для хранения информации о пользователях
- Модель Categories позволяет группировать задачи по темам
- Модель Task связывает пользователей и категории, автоматически сохраняет дату создания
- Используется стандартная ORM Django для работы с базой данных


## МОДУЛЬ 2

Реализует сериализаторы для преобразования моделей в JSON и обратно с валидацией данных.

### Структура:

UserSerializer (ModelSerializer) – сериализатор для модели User
- Поля: id, name, birth_date, password
- Все поля доступны для чтения и записи

CategoriesSerializer (ModelSerializer) – сериализатор для модели Categories
- Поля: id, name, tasks
- tasks – read_only, возвращает список строковых представлений связанных задач

TaskSerializer (ModelSerializer) – сериализатор для модели Task
- Поля: id, name_task, description, user (read_only), user_id (write_only), categories (read_only), categories_id (write_only), created_at (read_only)
- user_id – PrimaryKeyRelatedField, ожидает ID существующего пользователя
- categories_id – PrimaryKeyRelatedField (many=True), ожидает список ID существующих категорий

### Особенности:
- При создании задачи нужно передать user_id и categories_id
- При чтении задачи возвращается вложенный объект user и список categories
- Сериализаторы автоматически обрабатывают валидацию данных
- Поддержка массовых операций (many=True)


## МОДУЛЬ 3

Реализует ViewSet'ы для обработки HTTP-запросов (CRUD-операции) с поддержкой фильтрации, кеширования и массовых операций.

### Структура:

UserViewSet (ModelViewSet)
- queryset: User.objects.all()
- serializer_class: UserSerializer
- get_queryset(): фильтрация по параметру 'name' (частичное совпадение, без учёта регистра)
- retrieve(): декорирован cache_page(60 * 15) – кеширование на 15 минут
- create(): поддержка массового создания (если request.data – список)
- update(): поддержка массового обновления (требует наличие id в каждом объекте)
- partial_update(): поддержка массового частичного обновления
- destroy(): удаление одного или нескольких пользователей через параметр '?ids=1,2,3'

TaskViewSet (ModelViewSet)
- queryset: Task.objects.all()
- serializer_class: TaskSerializer
- get_queryset(): фильтрация по параметрам 'user_id' и 'name_task'
- retrieve(): кеширование на 15 минут
- create(), update(), partial_update(), destroy() – с поддержкой массовых операций

CategoriesViewSet (ModelViewSet)
- queryset: Categories.objects.all()
- serializer_class: CategoriesSerializer
- create(), update(), partial_update(), destroy() – с поддержкой массовых операций

### Особенности:
- Все ViewSet'ы наследуются от ModelViewSet, что даёт полный CRUD автоматически
- Массовые операции: если в теле запроса передан список объектов, операция применяется ко всем
- Массовое удаление через GET-параметр ids (например, `?ids=1,2,3`)
- GET-запросы кешируются на 15 минут через cache_page
- Фильтрация реализована через переопределение get_queryset()


## МОДУЛЬ 4

Реализует настройки аутентификации, авторизации, пагинации, троттлинга и документации API.

### Структура:

Аутентификация (JWT)
- DEFAULT_AUTHENTICATION_CLASSES: JWTAuthentication
- Эндпоинты: /api/token/ (получение токена), /api/token/refresh/ (обновление токена)
- Токен передаётся в заголовке: Authorization: Bearer <access_token>

Авторизация (Permissions)
- DEFAULT_PERMISSION_CLASSES: IsAuthenticatedOrReadOnly
- GET-запросы доступны всем (чтение)
- POST, PUT, PATCH, DELETE – только авторизованным пользователям

Пагинация
- DEFAULT_PAGINATION_CLASS: PageNumberPagination
- PAGE_SIZE: 10 объектов на страницу
- Клиент может листать через параметр ?page=2

Троттлинг (ограничение запросов)
- AnonRateThrottle: 100 запросов в час для анонимов
- UserRateThrottle: 1000 запросов в час для авторизованных


### Эндпоинты:

Метод\Эндпоинт\Описание\Авторизация 
GET - /api/v1/users/ - Список пользователей (фильтр: ?name=) - Нет 
GET - /api/v1/users/{id}/ - Детали пользователя - Нет 
POST - /api/v1/users/ - Создать одного или нескольких пользователей - Да 
PATCH - /api/v1/users/{id}/ - Частично обновить пользователя - Да 
PATCH - /api/v1/users/ - Обновить группу пользователей - Да 
DELETE - /api/v1/users/{id}/ - Удалить пользователя - Да 
DELETE - /api/v1/users/?ids=1,2,3 - Удалить группу пользователей - Да 
GET - /api/v1/tasks/ - Список задач (фильтры: ?user_id=, ?name_task=) - Нет 
GET - /api/v1/tasks/{id}/ - Детали задачи - Нет 
POST - /api/v1/tasks/ - Создать одну или несколько задач - Да 
PATCH - /api/v1/tasks/{id}/ - Частично обновить задачу - Да 
PATCH - /api/v1/tasks/ - Обновить группу задач - Да 
DELETE - /api/v1/tasks/{id}/ - Удалить задачу - Да 
DELETE - /api/v1/tasks/?ids=1,2,3 - Удалить группу задач - Да 
GET - /api/v1/categories/ - Список категорий - Нет 
GET - /api/v1/categories/{id}/ - Детали категории - Нет 
POST - /api/v1/categories/ - Создать одну или несколько категорий - Да 
PATCH - /api/v1/categories/{id}/ - Частично обновить категорию - Да
PATCH - /api/v1/categories/ - Обновить группу категорий - Да 
DELETE - /api/v1/categories/{id}/ - Удалить категорию - Да 
DELETE - /api/v1/categories/?ids=1,2,3 - Удалить группу категорий - Да 
POST - /api/token/ - Получить JWT-токен - Нет 
POST - /api/token/refresh/ - Обновить access-токен - Нет 

### Особенности:
- Все защищённые эндпоинты требуют заголовок Authorization: Bearer <token>
- При превышении лимита запросов сервер возвращает ошибку 429
- Пагинированные ответы содержат count, next, previous, results
- GET-запросы кешируются на 15 минут
