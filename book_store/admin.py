from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Product, Author, Review, Event, User, Coffee, EventDate, Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('item_type', 'item_id', 'event_date_id', 'title', 'price', 'quantity')
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'phone', 'total_price', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('email', 'phone', 'id')
    readonly_fields = ('created_at',)
    inlines = [OrderItemInline]

admin.site.register(Author)
admin.site.register(Review)
admin.site.register(Product)
admin.site.register(Event)
admin.site.register(EventDate)
admin.site.register(Coffee)
admin.site.register(User, UserAdmin)
