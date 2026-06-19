from django.urls import path
from .views import (
    product_detail,
    product_list,
    coffee_list,
    event_list,
    user_login,
    user_registration,
    create_review,
    whoami,
    update_me,
    review_list,
    add_favorite,
    remove_favorite,
    my_favorites,
    add_to_cart,
    cart_detail,
    update_cart_item,
    remove_cart_item,
    merge_cart,
    create_order,
    my_orders,
)

urlpatterns = [
    # AUTH
    path('register/', user_registration, name='api_register'),
    path('login/', user_login, name='api_login'),
    path('whoami/', whoami, name='api_whoami'),
    path('users/me/', update_me, name='update_me'),

    # PRODUCTS
    path('products/', product_list, name='product-list'),      # список книг
    path('products/<int:pk>/', product_detail, name='product-detail'), # отдельная книга по ID

    # COFFEE
    path('coffee/', coffee_list, name='coffee-list'),      # список кофе

    # EVENTS
    path('events/', event_list, name='event-list'),      # список книг

    # REVIEWS
    path('reviews/', review_list, name='review-list'),
    path('reviews/create/', create_review, name='create_review'),

    # FAVORITES
    path('favourites/add/<int:product_id>', add_favorite, name='add_favorite'),
    path('favourites/delete/<int:product_id>', remove_favorite, name='delete_favourite'),
    path('favourites/', my_favorites, name='favourites'),

    # CART
    path('cart/', cart_detail, name='cart_detail'),
    path('cart/add/', add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>', update_cart_item, name='update_cart_item'),
    path('cart/remove/<int:item_id>', remove_cart_item, name='remove_cart_item'),
    path('cart/merge/', merge_cart, name='merge_cart'),

    # ORDERS
    path('orders/', my_orders, name='my_orders'),
    path('orders/create/', create_order, name='create_order'),
]
