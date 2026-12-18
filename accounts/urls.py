
from django.urls import path
from . import views
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView
)

urlpatterns = [
    path('register/', views.register, name='register'),

    path(
    'login/',
    views.RoleBasedLoginView.as_view(),
    name='login'
),

    path(
    'seller/register/',
    views.seller_register,
    name='seller_register'
    ),
    path(
        'seller/dashboard/',
        views.seller_dashboard,
        name='seller_dashboard'
    ),

    path(
    'seller/orders/',
    views.seller_orders,
    name='seller_orders'
),

    path(
    'customer/dashboard/',
    views.customer_dashboard,
    name='customer_dashboard'
),
path(
    'admin/dashboard/',
    views.admin_dashboard,
    name='admin_dashboard'
),

path(
    'admin/customers/',
    views.admin_customers,
    name='admin_customers'
),

path(
    'admin/sellers/',
    views.admin_sellers,
    name='admin_sellers'
),
path('logout/', views.logout_view, name='logout'),

# Forgot Password
path(
    'forgot-password/',
    PasswordResetView.as_view(
        template_name='registration/password_reset_form.html',
        email_template_name='registration/password_reset_email.html',
        subject_template_name='registration/password_reset_subject.txt',
        success_url='/forgot-password/done/'
    ),
    name='password_reset'
),

path(
    'forgot-password/done/',
    PasswordResetDoneView.as_view(
        template_name='registration/password_reset_done.html'
    ),
    name='password_reset_done'
),

path(
    'reset/<uidb64>/<token>/',
    PasswordResetConfirmView.as_view(
        template_name='registration/password_reset_confirm.html'
    ),
    name='password_reset_confirm'
),

path(
    'reset/done/',
    PasswordResetCompleteView.as_view(
        template_name='registration/password_reset_complete.html'
    ),
    name='password_reset_complete'
),


# Forgot Password

path(
    'forgot-password/',
    PasswordResetView.as_view(
        template_name='registration/password_reset_form.html',
        email_template_name='registration/password_reset_email.html',
        subject_template_name='registration/password_reset_subject.txt',
        success_url='/forgot-password/done/',
        html_email_template_name='registration/password_reset_email.html',
    ),
    name='password_reset'
),

path(
    'forgot-password/done/',
    PasswordResetDoneView.as_view(
        template_name='registration/password_reset_done.html'
    ),
    name='password_reset_done'
),

path(
    'reset/<uidb64>/<token>/',
    PasswordResetConfirmView.as_view(
        template_name='registration/password_reset_confirm.html'
    ),
    name='password_reset_confirm'
),

path(
    'reset/done/',
    PasswordResetCompleteView.as_view(
        template_name='registration/password_reset_complete.html'
    ),
    name='password_reset_complete'
),

path(
    'add-address/',
    views.add_address,
    name='add_address'
),

path(
    'my-addresses/',
    views.my_addresses,
    name='my_addresses'
),
path(
    'edit-address/<int:address_id>/',
    views.edit_address,
    name='edit_address'
),

path(
    'delete-address/<int:address_id>/',
    views.delete_address,
    name='delete_address'
),


]
