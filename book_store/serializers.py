from rest_framework import serializers
from .models import Product, Review, Event, User, Cart, CartItem, Coffee, EventDate, Order, OrderItem

class OrderItemSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    genre = serializers.SerializerMethodField()
    author = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            'id', 'item_type', 'item_id', 'event_date_id',
            'title', 'price', 'quantity', 'image_url', 'genre', 'author',
        ]
        read_only_fields = ['id']

    def _get_book_product(self, obj):
        if obj.item_type != 'book':
            return None
        if not hasattr(obj, '_book_product'):
            obj._book_product = Product.objects.select_related('author').filter(id=obj.item_id).first()
        return obj._book_product

    def get_image_url(self, obj):
        product = self._get_book_product(obj)
        return product.image_url if product else None

    def get_genre(self, obj):
        product = self._get_book_product(obj)
        return product.genre if product else None

    def get_author(self, obj):
        product = self._get_book_product(obj)
        return product.author.name if product and product.author else None

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'user', 'email', 'phone', 'total_price', 'status', 'created_at', 'items']
        read_only_fields = ['id', 'user', 'total_price', 'status', 'created_at']

class OrderCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)
    # Новое поле для разделения флоу оформления
    checkout_type = serializers.ChoiceField(choices=[('book', 'Книги'), ('event', 'Ивенты')])
    session_id = serializers.CharField(required=False, allow_null=True, allow_blank=True)

class EventDateSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventDate
        fields = ['id', 'event', 'event_date', 'tickets_available', 'created_at']
        read_only_fields = ['id', 'created_at']

class EventSerializer(serializers.ModelSerializer):
    dates = EventDateSerializer(many=True, read_only=True)

    class Meta:
        model = Event
        fields = '__all__'

class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'product', 'rating', 'text', 'created_at', 'user_id', 'user']
        read_only_fields = ['id', 'created_at']

class ProductSerializer(serializers.ModelSerializer):
    is_favorite = serializers.BooleanField(read_only=True, default=False)

    author = serializers.SlugRelatedField(
            slug_field='name',
            read_only=True   # если менять автора через этот сериализатор не нужно
        )
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = '__all__'

class CoffeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coffee
        fields = '__all__'

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})  # Пароль виден только на запись
    first_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    last_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    patronymic = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'role', 'password', 'first_name', 'last_name', 'patronymic']

    def create(self, validated_data):
        # Используем create_user, чтобы правильно хэшировать пароль
        user = User.objects.create_user(**validated_data)
        return user

class CartItemSerializer(serializers.ModelSerializer):
    product = serializers.SerializerMethodField()
    event = serializers.SerializerMethodField()
    event_date = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            'id', 'item_type', 'item_id', 'event_date_id',
            'quantity', 'cart', 'product', 'event', 'event_date',
        ]
        read_only_fields = ['id', 'cart', 'item_id', 'event_date_id', 'product', 'event', 'event_date']

    def get_product(self, obj):
        if obj.item_type != 'book':
            return None
        product = Product.objects.filter(id=obj.item_id).first()
        return ProductSerializer(product).data if product else None

    def get_event_date(self, obj):
        if obj.item_type != 'event' or not obj.event_date_id:
            return None
        event_date = EventDate.objects.filter(id=obj.event_date_id).first()
        return EventDateSerializer(event_date).data if event_date else None

    def get_event(self, obj):
        if obj.item_type != 'event':
            return None
        event = Event.objects.filter(id=obj.item_id).first()
        return EventSerializer(event).data if event else None


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'user', 'session_id', 'created_at', 'items']
        read_only_fields = ['id', 'created_at']
