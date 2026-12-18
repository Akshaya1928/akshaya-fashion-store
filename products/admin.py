
from django.contrib import admin
from .models import Product, Wishlist, Cart, Order, OrderItem


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer',
        'total_amount',
        'status',
        'created_at'
    )

    list_filter = ('status', 'created_at')
    search_fields = ('customer__username',)
    list_editable = ('status',)


admin.site.register(Product)
admin.site.register(Wishlist)
admin.site.register(Cart)
admin.site.register(OrderItem)
