from django.db import transaction
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from django.db.models import Q, Exists, OuterRef, Value, BooleanField
from django.shortcuts import get_object_or_404
from .models import Product, Event, EventDate, User, Review, Favorite, Cart, CartItem, Coffee, Order, OrderItem
from .serializers import (
    ProductSerializer,
    EventSerializer,
    UserSerializer,
    ReviewSerializer,
    CartItemSerializer,
    CartSerializer,
    CoffeeSerializer,
    OrderCreateSerializer,
    OrderSerializer,
)

@api_view(['POST'])
def create_order(request):
    """
    Оформление заказа из текущей корзины по конкретному типу (book или event).
    JSON на вход:
    {
        "email": "user@example.com",
        "phone": "+79991112233",
        "checkout_type": "book"     <-- или "event"
    }
    """
    serializer = OrderCreateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data['email']
    phone = serializer.validated_data['phone']
    checkout_type = serializer.validated_data['checkout_type']

    try:
        cart = _get_or_create_cart(request)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    # ВАЖНО: Фильтруем элементы корзины только по выбранному типу для этого заказа
    cart_items = cart.items.filter(item_type=checkout_type)

    if not cart_items.exists():
        return Response(
            {'error': f'В корзине нет товаров типа "{checkout_type}" для оформления'},
            status=status.HTTP_400_BAD_REQUEST
        )

    with transaction.atomic():
        # Создаем общую шапку заказа
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            email=email,
            phone=phone,
            total_price=0,
            status='pending'
        )

        total_price = 0

        # Обрабатываем только выбранный тип
        for item in cart_items:
            if item.item_type == 'book':
                product = get_object_or_404(Product, id=item.item_id)
                price = product.price
                title = product.title

            elif item.item_type == 'event':
                event_date = get_object_or_404(EventDate, id=item.event_date_id)
                event = event_date.event
                price = event.price
                title = f"{event.title} — {event_date.event_date}"
            else:
                continue

            item_total = price * item.quantity
            total_price += item_total

            OrderItem.objects.create(
                order=order,
                item_type=item.item_type,
                item_id=item.item_id,
                event_date_id=item.event_date_id if item.item_type == 'event' else None,
                title=title,
                price=price,
                quantity=item.quantity
            )

        # Записываем посчитанную сумму именно для этой группы товаров
        order.total_price = total_price
        order.save()

        # Удаляем из корзины только те товары, которые вошли в этот заказ
        # Все остальные типы товаров останутся нетронутыми
        cart_items.delete()

    return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_orders(request):
    """
    Список заказов текущего пользователя с позициями каждого заказа.
    Доступно только авторизованным пользователям.
    """
    limit = int(request.query_params.get('limit', 10))
    offset = int(request.query_params.get('offset', 0))

    queryset = (
        Order.objects.filter(user=request.user)
        .prefetch_related('items')
        .order_by('-created_at')
    )
    total = queryset.count()
    orders = queryset[offset:offset + limit]

    serializer = OrderSerializer(orders, many=True)
    return Response({
        'total': total,
        'limit': limit,
        'offset': offset,
        'next_offset': offset + limit if offset + limit < total else None,
        'results': serializer.data,
    }, status=status.HTTP_200_OK)


# PRODUCT
@api_view(['GET'])
def product_detail(request, pk):
    product = get_object_or_404(Product, id=pk)
    serializer = ProductSerializer(product)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
def product_list(request):
    # Параметры пагинации
    limit = int(request.query_params.get('limit', 10))
    offset = int(request.query_params.get('offset', 0))

    # Параметры фильтрации
    genres = request.query_params.getlist('genre')
    ids = request.query_params.getlist('id')
    search = request.query_params.get('search', '').strip()

    # Базовый queryset (сортировка по убыванию created_at)
    queryset = Product.objects.all().order_by('-created_at')

    # Поиск по названию книги или имени автора
    if search:
        queryset = queryset.filter(
            Q(title__icontains=search) |
            Q(author__name__icontains=search)
        )

    # Фильтр по жанрам
    if genres:
        queryset = queryset.filter(genre__in=genres)

    # Фильтр по ID
    if ids:
        queryset = queryset.filter(id__in=ids)

    # Аннотация «избранное»
    user = request.user
    if user.is_authenticated:
        queryset = queryset.annotate(
            is_favorite=Exists(
                Favorite.objects.filter(user=user, product=OuterRef('pk'))
            )
        )
    else:
        queryset = queryset.annotate(
            is_favorite=Value(False, output_field=BooleanField())
        )

    # Общее количество записей (до пагинации)
    total = queryset.count()

    # Применяем пагинацию
    products = queryset[offset:offset + limit]

    # Сериализация
    serializer = ProductSerializer(products, many=True)

    # Ответ с мета-информацией
    return Response({
        'total': total,
        'limit': limit,
        'offset': offset,
        'next_offset': offset + limit if offset + limit < total else None,
        'results': serializer.data
    }, status=status.HTTP_200_OK)

# COFFEE
@api_view(['GET'])
def coffee_list(request):
    # Получаем параметры из запроса
    limit = int(request.query_params.get('limit', 10))    # по умолчанию 10
    offset = int(request.query_params.get('offset', 0))   # по умолчанию 0

    # Базовый queryset (сортировка по убыванию created_at)
    queryset = Coffee.objects.all().order_by('-created_at')

    # Общее количество записей (до пагинации)
    total = queryset.count()

    # Применяем пагинацию (limit/offset)
    coffee = queryset[offset:offset + limit]

    # Сериализуем полученные объекты
    serializer = CoffeeSerializer(coffee, many=True)

    # Формируем ответ с мета-информацией
    return Response({
        'total': total,
        'limit': limit,
        'offset': offset,
        'next_offset': offset + limit if offset + limit < total else None,
        'results': serializer.data
    }, status=status.HTTP_200_OK)

# REVIEW
@api_view(['GET'])
def review_list(request):
    # Получаем параметры из запроса
    limit = int(request.query_params.get('limit', 10))    # по умолчанию 10
    offset = int(request.query_params.get('offset', 0))   # по умолчанию 0
    user_id = request.query_params.get('user_id')

    # Базовый queryset (сортировка по убыванию created_at)
    queryset = Review.objects.all().order_by('-created_at')

    if user_id is not None:
        try:
            user_id = int(user_id)
            queryset = queryset.filter(user_id=user_id)  # или author_id, смотря как поле называется
        except ValueError:
            return Response({'error': 'user_id must be an integer'}, status=400)

    # Общее количество записей (до пагинации)
    total = queryset.count()

    # Применяем пагинацию (limit/offset)
    reviews = queryset[offset:offset + limit]

    # Сериализуем полученные объекты
    serializer = ReviewSerializer(reviews, many=True)

    # Формируем ответ с мета-информацией
    return Response({
        'total': total,
        'limit': limit,
        'offset': offset,
        'next_offset': offset + limit if offset + limit < total else None,
        'results': serializer.data
    }, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_review(request):
    """
    Создание отзыва к книге. Доступно только авторизованным пользователям.
    Ожидает JSON: {"product": id, "rating": 1-5, "text": "текст"}
    """
    # Проверяем, существует ли товар
    product_id = request.data.get('product')
    if not product_id:
        return Response({'error': 'Не указан product'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return Response({'error': 'Товар не найден'}, status=status.HTTP_404_NOT_FOUND)

    # Подготавливаем данные: добавляем текущего пользователя
    data = {
        'user': request.user.id,   # <-- берём авторизованного пользователя
        'product': product.id,
        'rating': request.data.get('rating'),
        'text': request.data.get('text'),
    }

    serializer = ReviewSerializer(data=data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# EVENT
@api_view(['GET'])
def event_list(request):
    # Получаем параметры из запроса
    limit = int(request.query_params.get('limit', 10))    # по умолчанию 10
    offset = int(request.query_params.get('offset', 0))   # по умолчанию 0
    ids = request.query_params.getlist('id')

    # Базовый queryset (сортировка по убыванию created_at)
    queryset = Event.objects.all().order_by('-created_at')

    if ids:
        queryset = queryset.filter(id__in=ids)

    # Общее количество записей (до пагинации)
    total = queryset.count()

    # Применяем пагинацию (limit/offset)
    events = queryset[offset:offset + limit]

    # Сериализуем полученные объекты
    serializer = EventSerializer(events, many=True)

    # Формируем ответ с мета-информацией
    return Response({
        'total': total,
        'limit': limit,
        'offset': offset,
        'next_offset': offset + limit if offset + limit < total else None,
        'results': serializer.data
    }, status=status.HTTP_200_OK)

# AUTH
@api_view(['POST'])
def user_registration(request):
    """
    Регистрация нового пользователя.
    Ожидает JSON: { "username": "...", "email": "...", "password": "...", "phone": "...", "role": "..." }
    """
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        # Убираем пароль из данных, чтобы сохранить через create_user (хэширование)
        user_data = serializer.validated_data
        password = user_data.pop('password')
        user = User.objects.create_user(**user_data, password=password)
        # Создаём токен для нового пользователя
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'user': UserSerializer(user).data,
            'token': token.key
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def user_login(request):
    """
    Логин пользователя.
    Ожидает JSON: { "username": "...", "password": "..." }
    Возвращает токен и id пользователя.
    """
    username = request.data.get('username')
    password = request.data.get('password')
    if not username or not password:
        return Response(
            {'error': 'Необходимо указать username и password'},
            status=status.HTTP_400_BAD_REQUEST
        )
    user = authenticate(request, username=username, password=password)
    if user is not None:
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.id,
            'username': user.username,
            'email': user.email
        })
    else:
        return Response(
            {'error': 'Неверные учётные данные'},
            status=status.HTTP_401_UNAUTHORIZED
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def whoami(request):
    user = request.user
    serializer = UserSerializer(user)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_me(request):
    user = request.user
    serializer = UserSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# FAVORITE
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_favorite(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, product=product)
    if not created:
        return Response({'detail': 'Already in favorites'}, status=status.HTTP_200_OK)
    return Response({'detail': 'Added to favorites'}, status=status.HTTP_201_CREATED)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_favorite(request, product_id):
    deleted, _ = Favorite.objects.filter(user=request.user, product_id=product_id).delete()
    if deleted:
        return Response({'detail': 'Removed from favorites'}, status=status.HTTP_200_OK)
    return Response({'detail': 'Not found in favorites'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_favorites(request):
    limit = int(request.query_params.get('limit', 10))
    offset = int(request.query_params.get('offset', 0))
    # берём продукты, которые пользователь добавил в избранное
    queryset = Product.objects.filter(favorited_by__user=request.user).order_by('-favorited_by__created_at')
    total = queryset.count()
    products = queryset[offset:offset+limit]
    serializer = ProductSerializer(products, many=True)
    return Response({
        'total': total,
        'limit': limit,
        'offset': offset,
        'next_offset': offset+limit if offset+limit < total else None,
        'results': serializer.data
    })

# CART
def _get_or_create_cart(request):
    """
    Вспомогательная функция: возвращает корзину пользователя или гостя.
    """
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        # session_id должен передаваться явно или генерироваться на клиенте
        session_id = request.query_params.get('session_id') or request.data.get('session_id')
        if not session_id:
            raise ValueError('session_id обязателен для неавторизованного пользователя')
        cart, _ = Cart.objects.get_or_create(session_id=session_id)
    return cart


@api_view(['GET'])
def cart_detail(request):
    try:
        cart = _get_or_create_cart(request)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    serializer = CartSerializer(cart)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def add_to_cart(request):
    try:
        cart = _get_or_create_cart(request)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    item_type = request.data.get('item_type')
    item_id = request.data.get('item_id')
    quantity = int(request.data.get('quantity', 1))

    if not item_type or not item_id:
        return Response({'error': 'item_type and item_id required'}, status=status.HTTP_400_BAD_REQUEST)

    # Проверяем, существует ли товар/дата ивента
    event_date_id = None
    if item_type == 'book':
        if not Product.objects.filter(id=item_id).exists():
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
    elif item_type == 'event':
        # item_id с фронтенда — это id EventDate (конкретный сеанс)
        try:
            event_date = EventDate.objects.select_related('event').get(id=item_id)
        except EventDate.DoesNotExist:
            return Response({'error': 'Event date not found'}, status=status.HTTP_404_NOT_FOUND)
        event_date_id = event_date.id
        item_id = event_date.event_id
    else:
        return Response({'error': 'item_type must be "book" or "event"'}, status=status.HTTP_400_BAD_REQUEST)

    # Ищем существующий элемент в корзине
    lookup = {'cart': cart, 'item_type': item_type}
    if item_type == 'event':
        lookup['event_date_id'] = event_date_id
    else:
        lookup['item_id'] = item_id

    cart_item, created = CartItem.objects.get_or_create(
        **lookup,
        defaults={'item_id': item_id, 'quantity': quantity}
    )
    if not created:
        cart_item.quantity += quantity
        cart_item.save()

    serializer = CartItemSerializer(cart_item)
    return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@api_view(['PATCH'])
def update_cart_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    # Проверяем, что корзина принадлежит текущему пользователю/сессии
    try:
        cart = _get_or_create_cart(request)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    if cart_item.cart != cart:
        return Response({'error': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

    quantity = request.data.get('quantity')
    if quantity is not None:
        cart_item.quantity = max(1, int(quantity))
        cart_item.save()

    serializer = CartItemSerializer(cart_item)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['DELETE'])
def remove_cart_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    try:
        cart = _get_or_create_cart(request)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    if cart_item.cart != cart:
        return Response({'error': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

    cart_item.delete()
    return Response({'detail': 'Item removed'}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def merge_cart(request):
    """
    Объединение гостевой корзины с корзиной авторизованного пользователя.
    Ожидает session_id в теле запроса.
    """
    session_id = request.data.get('session_id')
    if not session_id:
        return Response({'error': 'session_id required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        guest_cart = Cart.objects.get(session_id=session_id)
    except Cart.DoesNotExist:
        return Response({'error': 'Guest cart not found'}, status=status.HTTP_404_NOT_FOUND)

    user_cart, _ = Cart.objects.get_or_create(user=request.user)

    for item in guest_cart.items.all():
        lookup = {'cart': user_cart, 'item_type': item.item_type}
        if item.item_type == 'event':
            lookup['event_date_id'] = item.event_date_id
        else:
            lookup['item_id'] = item.item_id

        existing_item = CartItem.objects.filter(**lookup).first()
        if existing_item:
            existing_item.quantity += item.quantity
            existing_item.save()
        else:
            item.cart = user_cart
            item.save()

    guest_cart.delete()
    serializer = CartSerializer(user_cart)
    return Response(serializer.data, status=status.HTTP_200_OK)
