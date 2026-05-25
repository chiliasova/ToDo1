from django.shortcuts import render

from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from rest_framework import viewsets, status
from rest_framework.response import Response

from .models import User, Task, Categories
from .serializers import UserSerializer, TaskSerializer, CategoriesSerializer


#ДЛЯ USER

# Объявляем класс, наследующий ModelViewSet — готовый набор действий для CRUD (list, retrieve, create, update, partial_update, destroy)
class UserViewSet(viewsets.ModelViewSet):
    # Документирующая строка: объясняет назначение класса, особенности кеширования и фильтрации
    """Представление для работы с пользователями.

    Поддерживает все CRUD-операции, включая массовое создание,
    обновление и удаление. GET-запросы кешируются на 15 минут.
    Фильтрация списка возможна по GET-параметру `name` (поиск по подстроке).
    """

    # Указываем, что для преобразования объектов в JSON и обратно используется UserSerializer
    serializer_class = UserSerializer
    # Определяем базовый набор записей: все объекты модели User
    queryset = User.objects.all()

    # Переопределяем метод, чтобы добавить фильтрацию по имени
    def get_queryset(self):
        # Вызываем родительский метод, получая стандартный queryset
        qs = super().get_queryset()
        # Берём из параметров строки запроса значение по ключу 'name'
        name = self.request.query_params.get('name')
        # Если клиент передал имя, отбираем только тех пользоватлей, чьё имя содержит эту подстроку (без учёта регистра)
        if name:
            qs = qs.filter(name__icontains=name)
        # Возвращаем отфильтрованный (или исходный) queryset
        return qs

    def list(self, request, *args, **kwargs):
        # Просто вызываем родительскую реализацию — она вернёт список авторов в JSON
        return super().list(request, *args, **kwargs)

    # кешируем детальный просмотр одного пользователя
    @method_decorator(cache_page(60 * 15))
    def retrieve(self, request, *args, **kwargs):
        # Родительский retrieve извлекает объект по id и отдаёт его данные
        return super().retrieve(request, *args, **kwargs)

    # Обработчик POST-запросов — создание нового пользователя (или нескольких)
    def create(self, request, *args, **kwargs):
        # Проверяем, является ли тело запроса списком (массовое создание) или одиночным объектом
        many = isinstance(request.data, list)
        # Создаём сериализатор: если many=True, то он ожидает список объектов
        serializer = self.get_serializer(data=request.data, many=many)
        # Запускаем валидацию, при ошибке автоматически вернётся ответ 400 с деталями
        serializer.is_valid(raise_exception=True)
        # Сохраняем новые объекты в базе
        self.perform_create(serializer)
        # Собираем заголовки ответа, например Location для созданного ресурса
        headers = self.get_success_headers(serializer.data)
        # Отдаём сериализованные данные с HTTP-статусом 201 Created
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    # Полное обновление (PUT) одного или списка пользователей
    def update(self, request, *args, **kwargs):
        # Снова определяем, массовая операция или нет
        many = isinstance(request.data, list)
        if many:
            # Для списка из каждого элемента извлекаем id и находим соответствующий объект в базе
            instances = [User.objects.get(pk=item['id']) for item in request.data]
            # Создаём сериализатор с найденными объектами и новыми данными, many=True
            serializer = self.get_serializer(instances, data=request.data, many=True)
        else:
            # Для одиночного объекта получаем его стандартным методом (по id из URL)
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data)
        # Валидируем данные
        serializer.is_valid(raise_exception=True)
        # Сохраняем изменения
        self.perform_update(serializer)
        # Возвращаем обновлённые данные
        return Response(serializer.data)

    # Частичное обновление (PATCH) — работает как update, но с partial=True
    def partial_update(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        if many:
            instances = [User.objects.get(pk=item['id']) for item in request.data]
            # Обратите внимание: partial=True разрешает опускать обязательные поля
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    # Удаление (DELETE) — одного или нескольких авторов
    def destroy(self, request, *args, **kwargs):
        # Проверяем, передан ли GET-параметр ids
        ids = request.query_params.get('ids')
        if ids:
            # Разбиваем строку с id (например, "1,2,3") на список целых чисел
            ids_list = [int(pk) for pk in ids.split(',')]
            # Удаляем всех пользователей, чьи id попали в этот список
            User.objects.filter(pk__in=ids_list).delete()
            # Возвращаем 204 No Content — стандартный ответ успешного удаления
            return Response(status=status.HTTP_204_NO_CONTENT)
        # Если ids нет, вызываем стандартный destroy, который удаляет одного автора по id из URL
        return super().destroy(request, *args, **kwargs)


#ДЛЯ TASK
class TaskViewSet(viewsets.ModelViewSet):
    """Представление для работы с задачами.

    Поддерживает все CRUD-операции, включая массовые создание, обновление,
    удаление. GET-запросы кешируются. Можно фильтровать по пользователю и названию.
    """

    serializer_class = TaskSerializer
    queryset = Task.objects.all()

    def get_queryset(self):
        """Фильтрация задач по `user_id` и `name_task`."""
        qs = super().get_queryset()
        user_id = self.request.query_params.get('user_id')
        name_task = self.request.query_params.get('name_task')
        if user_id:
            qs = qs.filter(user_id=user_id)
        if name_task:
            qs = qs.filter(name_task__icontains=name_task)
        return qs

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @method_decorator(cache_page(60 * 15))
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """POST-создание одной или нескольких задач."""
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        """PUT-обновление одной задач или списка (каждый объект требует `id`)."""
        many = isinstance(request.data, list)
        if many:
            instances = [Task.objects.get(pk=item['id']) for item in request.data]  
            serializer = self.get_serializer(instances, data=request.data, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        """PATCH-частичное обновление одной или нескольких задач."""
        many = isinstance(request.data, list)
        if many:
            instances = [Book.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """DELETE-удаление одной задачи или списка через параметр `ids`."""
        ids = request.query_params.get('ids')
        if ids:
            ids_list = [int(pk) for pk in ids.split(',')]
            Task.objects.filter(pk__in=ids_list).delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return super().destroy(request, *args, **kwargs)


class CategoriesViewSet(viewsets.ModelViewSet):
    """Представление для работы с категориями.

    Поддерживает все CRUD-операции с массовыми действиями.
    GET-запросы кешируются, фильтрация по ` task_id`.
    """

    serializer_class = CategoriesSerializer
    queryset = Categories.objects.all()

    def get_queryset(self):
        """Фильтрация категорий по задаче."""
        return super().get_queryset()

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @method_decorator(cache_page(60 * 15))
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """POST-создание одного или нескольких категорий."""
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        """PUT-обновление одного категория или списка (каждый объект требует `id`)."""
        many = isinstance(request.data, list)
        if many:
            instances = [Categories.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        """PATCH-частичное обновление одного или нескольких категорий."""
        many = isinstance(request.data, list)
        if many:
            instances = [Categories.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """DELETE-удаление одной категории или списка через параметр `ids`."""
        ids = request.query_params.get('ids')
        if ids:
            ids_list = [int(pk) for pk in ids.split(',')]
            Categories.objects.filter(pk__in=ids_list).delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return super().destroy(request, *args, **kwargs)