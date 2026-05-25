from rest_framework import serializers
from .models import User, Categories, Task

class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для модели User.
    Преобразует объекты пользователей в JSON и обратно,
    включая поля id, name, birth_date и password.
    """
    class Meta:
        model = User
        fields = ['id', 'name', 'birth_date', 'password']


class CategoriesSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Categories.
    Преобразует объекты tasks в JSON.
    """
    tasks = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = Categories
        fields = ['id', 'name', 'tasks']


class TaskSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Task.
    При чтении отдаёт вложенный объект пользователя.
    При создании и обновлении принимает только id пользователя в поле user_id.
    """
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source='user', write_only=True
    )

    # Для ManyToMany связи с Categories
    categories = serializers.StringRelatedField(many=True, read_only=True)
    categories_id = serializers.PrimaryKeyRelatedField(
        queryset=Categories.objects.all(),
        many=True,
        source='categories',
        write_only=True
    )
    
    class Meta:
        model = Task
        fields = [
            'id', 'name_task', 'description', 'user', 
            'user_id', 'categories', 'categories_id', 'created_at'
        ]

