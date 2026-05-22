from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db import models
from django.utils import timezone
from django.core.validators import MaxValueValidator, MinValueValidator

class Author(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    country = models.CharField(max_length=255)


    def __str__(self):
        return self.name

class Product(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    publisher = models.CharField(max_length=255)
    year = models.IntegerField()
    genre = models.CharField(max_length=100)
    age_rating = models.CharField(max_length=20)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    old_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stock = models.IntegerField()
    short_description = models.TextField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image_url = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    sku = models.CharField(max_length=100)
    isbn = models.CharField(max_length=20)
    binding = models.CharField(max_length=100)
    pages = models.IntegerField()
    size = models.CharField(max_length=50)
    cover_type = models.CharField(max_length=100)
    author = models.ForeignKey(
            Author,
            on_delete=models.CASCADE,
            related_name='products',
            null=True,
            blank=True
        )


    def __str__(self):
        return self.title

class Coffee(models.Model):
    GROUPS = [
        ('special', 'Special'),
        ('coffee', 'Coffee'),
    ]

    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    composition = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    short_description = models.TextField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image_url = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    group = models.CharField(max_length=10, choices=GROUPS)

    def __str__(self):
        return self.title

class Review(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
            settings.AUTH_USER_MODEL,
            on_delete=models.CASCADE,
            related_name='reviews'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews',
        null=True,
        blank=True
    )
    rating = models.IntegerField(
            validators=[MinValueValidator(1), MaxValueValidator(5)]
        )
    text = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __int__(self):
        return self.rating

class Event(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    location = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.title

class EventDate(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='dates'   # теперь у event можно вызвать .dates.all()
    )
    event_date = models.DateTimeField()   # дата и время проведения
    tickets_available = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['event_date']  # по возрастанию даты
        unique_together = ('event', 'event_date')  # на одно событие нельзя добавить две одинаковые даты

    def __str__(self):
        return f"{self.event.title} — {self.event_date}"

class User(AbstractUser):
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, blank=True)
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    patronymic = models.CharField(max_length=255)

    # Переопределяем ManyToMany поля с уникальными related_name
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='book_store_user_set',  # уникальное имя
        blank=True,
        verbose_name='groups',
        help_text='The groups this user belongs to.',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='book_store_user_set',  # уникальное имя
        blank=True,
        verbose_name='user permissions',
        help_text='Specific permissions for this user.',
    )

    def __str__(self):
        return self.username

class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)  # полезно для сортировки и аналитики

    class Meta:
        # Запрещаем добавлять одну и ту же книгу в избранное дважды
        unique_together = ('user', 'product')
        ordering = ['-created_at']  # сначала новые

    def __str__(self):
        return f"{self.user} favorites {self.product}"

class Cart(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='cart'
    )
    session_id = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        unique=True,
        db_index=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    # Блок constraints удалён!

    def __str__(self):
        if self.user:
            return f"Cart of {self.user.username}"
        return f"Guest cart {self.session_id}"


class CartItem(models.Model):
    ITEM_TYPES = [
        ('book', 'Book'),
        ('event', 'Event'),
    ]

    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items'
    )
    item_type = models.CharField(max_length=10, choices=ITEM_TYPES)
    item_id = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'item_type', 'item_id')
        ordering = ['-id']

    def __str__(self):
        return f"{self.item_type} #{self.item_id} x{self.quantity}"
