from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Product, Author, Review, Event, User, Coffee, EventDate

# Register your models here.

admin.site.register(Author)
admin.site.register(Review)
admin.site.register(Product)
admin.site.register(Event)
admin.site.register(EventDate)
admin.site.register(Coffee)
admin.site.register(User, UserAdmin)
