from rest_framework import serializers
from .models import Product, Review, Event, User, Cart, CartItem, Coffee, EventDate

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
    class Meta:
        model = CartItem
        fields = ['id', 'item_type', 'item_id', 'quantity', 'cart']
        read_only_fields = ['id', 'cart']

    def validate_item_id(self, value):
        # Дополнительная проверка существования товара, если нужно
        return value

    def validate(self, data):
        # Проверка существования товара в зависимости от типа
        item_type = data.get('item_type')
        item_id = data.get('item_id')
        if item_type == 'book':
            if not Product.objects.filter(id=item_id).exists():
                raise serializers.ValidationError("Товар (book) не найден")
        elif item_type == 'event':
            if not Event.objects.filter(id=item_id).exists():
                raise serializers.ValidationError("Событие (event) не найдено")
        return data


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'user', 'session_id', 'created_at', 'items']
        read_only_fields = ['id', 'created_at']
