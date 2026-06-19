from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db import models
from django.utils import timezone
from django.core.validators import MaxValueValidator, MinValueValidator
from django.utils.translation import gettext_lazy as _

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает оплаты'),
        ('paid', 'Оплачен'),
        ('shipped', 'Отправлен'),
        ('completed', 'Завершен'),
        ('cancelled', 'Отменен'),
    ]

    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders'
    )
    email = models.EmailField(max_length=255)
    phone = models.CharField(_('Телефон'), max_length=20)
    total_price = models.DecimalField(_('Итого [₽]'), max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(_('Статус'), max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Заказ')
        verbose_name_plural = _('Заказы')

    def __str__(self):
        return f"Заказ #{self.id} - {self.status}"


class OrderItem(models.Model):
    ITEM_TYPES = [
        ('book', 'Book'),
        ('event', 'Event'),
    ]

    id = models.AutoField(primary_key=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    item_type = models.CharField(_('Тип продукта'), max_length=20, choices=ITEM_TYPES)
    item_id = models.PositiveIntegerField()
    event_date_id = models.PositiveIntegerField(_('ID мероприятия'), null=True, blank=True)
    title = models.CharField(_('Название'), max_length=255)
    price = models.DecimalField(_('Цена'), max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(_('Кол-во'), default=1)

    def __str__(self):
        return f"{self.title} (x{self.quantity})"

class Author(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(_('Имя'), max_length=255)
    country = models.CharField(_('Страна'), max_length=255)

    class Meta:
        verbose_name = _('Автор')
        verbose_name_plural = _('Авторы')

    def __str__(self):
        return self.name

class Product(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(_('Название'), max_length=255)
    publisher = models.CharField(_('Издательство'), max_length=255)
    year = models.IntegerField(_('Год'))
    genre = models.CharField(_('Жанр'), max_length=100)
    age_rating = models.CharField(_('Возрастной рейтинг'), max_length=20)
    price = models.DecimalField(_('Цена'), max_digits=10, decimal_places=2)
    old_price = models.DecimalField(_('Старая цена'), max_digits=10, decimal_places=2, null=True, blank=True)
    stock = models.IntegerField(_('Остаток'))
    short_description = models.TextField(_('Краткое описание'), null=True, blank=True)
    description = models.TextField(_('Описание'), null=True, blank=True)
    image_url = models.TextField(_('URL изображения'), null=True, blank=True)
    created_at = models.DateTimeField(_('Дата создания'), auto_now_add=True)
    sku = models.CharField(_('Артикул'), max_length=100)
    isbn = models.CharField(_('ISBN'), max_length=20)
    binding = models.CharField(_('Переплёт'), max_length=100)
    pages = models.IntegerField(_('Страницы'))
    size = models.CharField(_('Размер'), max_length=50)
    cover_type = models.CharField(_('Тип обложки'), max_length=100)
    author = models.ForeignKey(
            Author,
            on_delete=models.CASCADE,
            related_name='products',
            null=True,
            blank=True,
            verbose_name=_('Автор'),
        )

    class Meta:
        verbose_name = _('Книга')
        verbose_name_plural = _('Книги')

    def __str__(self):
        return self.title

class Coffee(models.Model):
    GROUPS = [
        ('special', _('Особый')),
        ('coffee', _('Кофе')),
    ]

    id = models.AutoField(primary_key=True)
    title = models.CharField(_('Название'), max_length=255)
    composition = models.CharField(_('Состав'), max_length=255)
    price = models.DecimalField(_('Цена'), max_digits=10, decimal_places=2)
    short_description = models.TextField(_('Краткое описание'), null=True, blank=True)
    description = models.TextField(_('Описание'), null=True, blank=True)
    image_url = models.TextField(_('URL изображения'), null=True, blank=True)
    created_at = models.DateTimeField(_('Дата создания'), auto_now_add=True)
    group = models.CharField(_('Группа'), max_length=10, choices=GROUPS)

    class Meta:
        verbose_name = _('Кофе')
        verbose_name_plural = _('Кофе')

    def __str__(self):
        return self.title

class Review(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
            settings.AUTH_USER_MODEL,
            on_delete=models.CASCADE,
            related_name='reviews',
            verbose_name=_('Пользователь'),
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews',
        null=True,
        blank=True,
        verbose_name=_('Товар'),
    )
    rating = models.IntegerField(
            _('Оценка'),
            validators=[MinValueValidator(1), MaxValueValidator(5)]
        )
    text = models.TextField(_('Текст'), null=True, blank=True)
    created_at = models.DateTimeField(_('Дата создания'), auto_now_add=True)

    class Meta:
        verbose_name = _('Отзыв')
        verbose_name_plural = _('Отзывы')

    def __int__(self):
        return self.rating

class Event(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(_('Название'), max_length=255)
    description = models.TextField(_('Описание'), null=True, blank=True)
    location = models.CharField(_('Место'), max_length=255)
    price = models.DecimalField(_('Цена'), max_digits=10, decimal_places=2)
    image_url = models.TextField(_('URL изображения'), null=True, blank=True)
    created_at = models.DateTimeField(_('Дата создания'), auto_now_add=True)

    class Meta:
        verbose_name = _('Мероприятие')
        verbose_name_plural = _('Мероприятия')

    def __str__(self):
        return self.title

class EventDate(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='dates',
        verbose_name=_('Мероприятие'),
    )
    event_date = models.DateTimeField(_('Дата и время'))
    tickets_available = models.PositiveIntegerField(_('Доступно билетов'), default=0)
    created_at = models.DateTimeField(_('Дата создания'), auto_now_add=True)

    class Meta:
        ordering = ['event_date']
        unique_together = ('event', 'event_date')
        verbose_name = _('Дата мероприятия')
        verbose_name_plural = _('Даты мероприятий')

    def __str__(self):
        return f"{self.event.title} — {self.event_date}"

class User(AbstractUser):
    phone = models.CharField(_('Телефон'), max_length=20, blank=True)
    role = models.CharField(_('Роль'), max_length=20, blank=True)
    email = models.EmailField(_('Адрес электронной почты'), unique=True)
    first_name = models.CharField(_('Имя'), max_length=255)
    last_name = models.CharField(_('Фамилия'), max_length=255)
    patronymic = models.CharField(_('Отчество'), max_length=255)

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='book_store_user_set',
        blank=True,
        verbose_name=_('Группы'),
        help_text=_('Группы, к которым принадлежит пользователь.'),
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='book_store_user_set',
        blank=True,
        verbose_name=_('Права пользователя'),
        help_text=_('Индивидуальные права данного пользователя.'),
    )

    class Meta:
        verbose_name = _('Пользователь')
        verbose_name_plural = _('Пользователи')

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
    # Для book — id книги; для event — id родительского мероприятия
    item_id = models.PositiveIntegerField()
    # Для event — id конкретной даты/сеанса (EventDate)
    event_date_id = models.PositiveIntegerField(null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['-id']
        constraints = [
            models.UniqueConstraint(
                fields=['cart', 'item_type', 'item_id'],
                condition=models.Q(event_date_id__isnull=True),
                name='unique_cart_book_item',
            ),
            models.UniqueConstraint(
                fields=['cart', 'item_type', 'event_date_id'],
                condition=models.Q(event_date_id__isnull=False),
                name='unique_cart_event_date',
            ),
        ]

    def __str__(self):
        if self.event_date_id:
            return f"{self.item_type} date #{self.event_date_id} x{self.quantity}"
        return f"{self.item_type} #{self.item_id} x{self.quantity}"
