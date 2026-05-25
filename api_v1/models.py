from django.db import models

class User(models.Model):
    name = models.CharField(max_length=255)
    birth_date = models.DateField()
    password = models.CharField(max_length=120)

    def __str__(self):
        return self.name


class Categories(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Task(models.Model):
    name_task = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    categories = models.ManyToManyField(Categories, related_name='tasks', blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')

    def __str__(self):
        return self.name_task





