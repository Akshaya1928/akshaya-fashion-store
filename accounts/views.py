
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, render, redirect
from .forms import CustomerRegistrationForm
from.forms import RoleLoginForm
from django.contrib.auth import logout
from products.models import Product,Order
from django.db.models import Sum
from accounts.models import User
from .models import CustomerAddress
from .forms import CustomerAddressForm
from django.contrib import messages


def register(request):

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')

    else:
        form = CustomerRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})

from .forms import SellerRegistrationForm
from django.shortcuts import render, redirect


def seller_register(request):

    if request.method == 'POST':
        form = SellerRegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')

    else:
        form = SellerRegistrationForm()

    return render(
        request,
        'accounts/seller_register.html',
        {'form': form}
    )

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect





@login_required
def seller_dashboard(request):

    if request.user.role != 'SELLER':
        return redirect('login')

    # Get products belonging to logged-in seller
    products = Product.objects.filter(seller=request.user)

    # Calculate dashboard statistics
    total_products = products.count()

    available_stock = sum(
        product.stock for product in products
    )

    out_of_stock = products.filter(stock=0).count()

    # Calculate in-stock products
    in_stock_products = products.filter(stock__gt=0).count()

    # Calculate stock availability percentage
    stock_percentage = (
        round((in_stock_products / total_products) * 100)
        if total_products > 0 else 0
    )

    # Find products with low stock (5 or below)
    low_stock_products = products.filter(stock__lte=5)

    # Count orders containing this seller's products
    total_orders = Order.objects.filter(
        items__product__seller=request.user
    ).distinct().count()

    context = {
        'total_products': total_products,
        'available_stock': available_stock,
        'out_of_stock': out_of_stock,
        'total_orders': total_orders,
        'low_stock_products': low_stock_products,
        'stock_percentage': stock_percentage,
    }

    return render(
        request,
        'accounts/seller_dashboard.html',
        context
    )



@login_required
def seller_orders(request):

    if request.user.role != 'SELLER':
        return redirect('login')

    orders = Order.objects.filter(
        items__product__seller=request.user
    ).distinct().order_by('-created_at')

    return render(
        request,
        'accounts/seller_orders.html',
        {
            'orders': orders
        }
    )

@login_required
def update_order_status(request, order_id):

    if request.user.role != 'SELLER':
        return redirect('login')

    if request.method == 'POST':

        order = get_object_or_404(
            Order,
            id=order_id,
            items__product__seller=request.user
        )

        new_status = request.POST.get('status')

        allowed_statuses = [
            'CONFIRMED',
            'PROCESSING',
            'SHIPPED',
            'DELIVERED',
            'CANCELLED'
        ]

        if new_status in allowed_statuses:
            order.status = new_status
            order.save()

    return redirect('seller_orders')


@login_required
def customer_dashboard(request):

    if request.user.role != 'CUSTOMER':
        return redirect('login')

    products = Product.objects.all().order_by('-id')[:8]

    return render(
        request,
        'accounts/customer_dashboard.html',
        {
            'products': products
        }
    )

from django.contrib.auth.views import LoginView
from django.urls import reverse




class RoleBasedLoginView(LoginView):

    template_name = 'accounts/login.html'
    form_class=RoleLoginForm

    def get_success_url(self):

        if self.request.user.role == 'SELLER':
            return reverse('seller_dashboard')

        elif self.request.user.role == 'CUSTOMER':
            return reverse('customer_dashboard')

        elif self.request.user.role == 'ADMIN':
            return reverse('admin_dashboard')

        return reverse('login')

@login_required
def admin_dashboard(request):

    if request.user.role != 'ADMIN':
        return redirect('login')

    total_customers = User.objects.filter(role='CUSTOMER').count()

    total_sellers = User.objects.filter(role='SELLER').count()

    total_products = Product.objects.count()

    total_orders = Order.objects.count()

    total_revenue = Order.objects.aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    context = {
        'total_customers': total_customers,
        'total_sellers': total_sellers,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
    }

    return render(
        request,
        'accounts/admin_dashboard.html',
        context
    )


@login_required
def admin_customers(request):

    # Allow only admin users
    if request.user.role != 'ADMIN':
        return redirect('login')

    # Fetch all registered customers
    customers = User.objects.filter(
        role='CUSTOMER'
    ).order_by('-date_joined')

    return render(
        request,
        'accounts/admin_customers.html',
        {
            'customers': customers
        }
    )


@login_required
def admin_sellers(request):

    # Allow only admin users
    if request.user.role != 'ADMIN':
        return redirect('login')

    # Fetch all registered sellers
    sellers = User.objects.filter(
        role='SELLER'
    ).order_by('-date_joined')

    return render(
        request,
        'accounts/admin_sellers.html',
        {
            'sellers': sellers
        }
    )


@login_required
def add_address(request):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    if request.method == 'POST':

        form = CustomerAddressForm(request.POST)

        if form.is_valid():

            address = form.save(commit=False)
            address.customer = request.user

            # Set only one default address per customer
            if address.is_default:
                CustomerAddress.objects.filter(
                    customer=request.user
                ).update(is_default=False)

            address.save()

            messages.success(
                request,
                "Delivery address added successfully!"
            )

            return redirect('my_addresses')

    else:
        form = CustomerAddressForm()

    return render(
        request,
        'accounts/add_address.html',
        {'form': form}
    )
@login_required
def my_addresses(request):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    addresses = CustomerAddress.objects.filter(
        customer=request.user
    ).order_by('-is_default', '-created_at')

    return render(
        request,
        'accounts/my_addresses.html',
        {'addresses': addresses}
    )

@login_required
def edit_address(request, address_id):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    address = get_object_or_404(
        CustomerAddress,
        id=address_id,
        customer=request.user
    )

    if request.method == 'POST':

        form = CustomerAddressForm(
            request.POST,
            instance=address
        )

        if form.is_valid():

            updated_address = form.save(commit=False)

            if updated_address.is_default:
                CustomerAddress.objects.filter(
                    customer=request.user
                ).exclude(id=address.id).update(
                    is_default=False
                )

            updated_address.save()

            messages.success(
                request,
                "Address updated successfully!"
            )

            return redirect('my_addresses')

    else:
        form = CustomerAddressForm(instance=address)

    return render(
        request,
        'accounts/edit_address.html',
        {'form': form}
    )

@login_required
def delete_address(request, address_id):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    address = get_object_or_404(
        CustomerAddress,
        id=address_id,
        customer=request.user
    )

    if request.method == 'POST':

        address.delete()

        messages.success(
            request,
            "Address deleted successfully!"
        )

    return redirect('my_addresses')



def logout_view(request):
    logout(request)
    return redirect('login')