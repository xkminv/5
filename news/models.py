from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

class Author(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    def __str__(self): return self.user.username

class Category(models.Model):
    name = models.CharField(max_length=64, unique=True, verbose_name="Категория")
    subscribers = models.ManyToManyField(User, related_name='categories', blank=True, verbose_name="Подписчики")
    def __str__(self): return self.name

class Post(models.Model):
    NW = 'NW'
    AR = 'AR'
    TYPES = [(NW, 'Новость'), (AR, 'Статья')]
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    post_type = models.CharField(max_length=2, choices=TYPES, default=NW)
    created_at = models.DateTimeField(auto_now_add=True)

    # Добавили связь с категориями
    categories = models.ManyToManyField(Category, through='PostCategory', verbose_name="Категории")

    title = models.CharField(max_length=255)
    text = models.TextField()
    def get_absolute_url(self): return reverse('post_detail', args=[str(self.id)])
    def __str__(self): return self.title

class PostCategory(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
