
from django.urls import path
from . import views

urlpatterns = [
    path(
        'add/',
        views.seller_add_product,
        name='seller_add_product'
    ),

path(
    'all/',
    views.customer_products,
    name='customer_products'
),

path(
    'wishlist/add/<int:product_id>/',
    views.add_to_wishlist,
    name='add_to_wishlist'
),
path(
    'my-wishlist/',
    views.my_wishlist,
    name='my_wishlist'
),
path(
    'wishlist/remove/<int:product_id>/',
    views.remove_from_wishlist,
    name='remove_from_wishlist'
),
path(
    'cart/add/<int:product_id>/',
    views.add_to_cart,
    name='add_to_cart'
),
path(
    'my-cart/',
    views.my_cart,
    name='my_cart'
),
path(
    'cart/update/<int:product_id>/',
    views.update_cart,
    name='update_cart'
),
path(
    'cart/remove/<int:product_id>/',
    views.remove_from_cart,
    name='remove_from_cart'
),
path(
    'checkout/',
    views.checkout,
    name='checkout'
),
path(
    'my-orders/',
    views.my_orders,
    name='my_orders'
),
path(
    'admin-orders/',
    views.admin_orders,
    name='admin_orders'
),

path(
    'update-order-status/<int:order_id>/',
    views.update_order_status,
    name='update_order_status'
),

path(
    'seller/my-products/',
    views.seller_my_products,
    name='seller_my_products'
),

path(
    'seller/orders/',
    views.seller_orders,
    name='seller_orders'
),

path(
    'cancel-order/<int:order_id>/',
    views.cancel_order,
    name='cancel_order'
),

path(
    'admin-products/',
    views.admin_products,
    name='admin_products'
),
path(
    'admin-delete/<int:product_id>/',
    views.admin_delete_product,
    name='admin_delete_product'
),
path(
    'seller/delete/<int:product_id>/',
    views.seller_delete_product,
    name='seller_delete_product'
),
path(
    'update-stock/<int:product_id>/',
    views.seller_update_stock,
    name='seller_update_stock'
),
path(
    'review/add/<int:product_id>/',
    views.add_review,
    name='add_review'
),

path('edit/<int:product_id>/', views.seller_edit_product, name='seller_edit_product'),
]
