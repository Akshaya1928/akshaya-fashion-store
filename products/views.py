

# Create your views here.

from django.core.cache import cache
from django.shortcuts import render, redirect ,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden, request
from django.db.models import Prefetch
from .forms import ProductForm
from .models import Product,Wishlist,Cart,Order,OrderItem,Review
from django.db import transaction
from accounts.models import CustomerAddress
from django.db.models import Q,Avg,Count
import hashlib
from django.views.decorators.http import require_POST

@login_required
def seller_add_product(request):

    # Alow only sellers
    if request.user.role != 'SELLER':
        return redirect('login')

    if request.method == 'POST':

        form = ProductForm(request.POST, request.FILES)

        if form.is_valid():

            product = form.save(commit=False)

            # Automatically assign logged-in seller
            product.seller = request.user

            product.save()

            # Clear cached customer products
            cache.delete('customer_products')

            messages.success(
                request,
                'Product added successfully!'
            )

            return redirect('seller_dashboard')

    else:
        form = ProductForm()

    return render(
        request,
        'products/add_product.html',
        {'form': form}
    )

@login_required
def seller_edit_product(request, product_id):

    if request.user.role != 'SELLER':
        return redirect('login')

    product = get_object_or_404(
        Product,
        id=product_id,
        seller=request.user
    )

    if request.method == 'POST':

        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product
        )

        if form.is_valid():
            form.save()
            return redirect('seller_products')

    else:
        form = ProductForm(instance=product)

    return render(
        request,
        'products/edit_product.html',
        {'form': form, 'product': product}
    )

@login_required
def seller_my_products(request):

    if request.user.role != 'SELLER':
        return HttpResponseForbidden("Sellers only.")

    products = Product.objects.filter(
        seller=request.user
    )

    return render(
        request,
        'products/seller_products.html',
        {'products': products}
    )




def customer_products(request):

    # Get search and filter values
    search_query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    sort_by = request.GET.get('sort', '').strip()

    # Create a unique cache key
    cache_data = f"{search_query}|{category}|{min_price}|{max_price}|{sort_by}"
    cache_key = "customer_products_reviews_" + hashlib.md5(
        cache_data.encode()
    ).hexdigest()

    # Check Redis cache
    products = cache.get(cache_key)

    if products is None:

        product_queryset = Product.objects.filter(
            stock__gt=0
        ).annotate(
            average_rating=Avg('reviews__rating'),
            review_count=Count('reviews')
        )

        # Search
        if search_query:
            product_queryset = product_queryset.filter(
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query)
            )

        # Category filter
        if category:
            product_queryset = product_queryset.filter(
                category__iexact=category
            )

        # Minimum price
        if min_price:
            try:
                product_queryset = product_queryset.filter(
                    price__gte=float(min_price)
                )
            except ValueError:
                pass

        # Maximum price
        if max_price:
            try:
                product_queryset = product_queryset.filter(
                    price__lte=float(max_price)
                )
            except ValueError:
                pass

        # Sorting
        if sort_by == 'price_low':
            product_queryset = product_queryset.order_by('price')

        elif sort_by == 'price_high':
            product_queryset = product_queryset.order_by('-price')

        else:
            product_queryset = product_queryset.order_by('-created_at')

        products = list(product_queryset)

        # Cache for 5 minutes
        cache.set(cache_key, products, 300)

    # Get available categories
    categories = Product.objects.values_list(
        'category', flat=True
    ).distinct()

    # Review eligibility
    delivered_product_ids = set()
    reviewed_product_ids = set()

    if request.user.is_authenticated and request.user.role == 'CUSTOMER':

        delivered_product_ids = set(
            OrderItem.objects.filter(
                order__customer=request.user,
                order__status='DELIVERED'
            ).values_list('product_id', flat=True)
        )

        reviewed_product_ids = set(
            Review.objects.filter(
                customer=request.user
            ).values_list('product_id', flat=True)
        )

    return render(
        request,
        'products/customer_products.html',
        {
            'products': products,
            'categories': categories,
            'search_query': search_query,
            'selected_category': category,
            'min_price': min_price,
            'max_price': max_price,
            'sort_by': sort_by,
            'delivered_product_ids': delivered_product_ids,
            'reviewed_product_ids': reviewed_product_ids,
        }
    )


@login_required
def add_to_wishlist(request, product_id):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Only customers can add wishlist items.")

    product = get_object_or_404(Product, id=product_id)

    Wishlist.objects.get_or_create(
        customer=request.user,
        product=product
    )

    return redirect('/products/all/')
@login_required
def my_wishlist(request):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    wishlist_items = Wishlist.objects.filter(
        customer=request.user
    ).select_related('product')

    return render(
        request,
        'products/my_wishlist.html',
        {'wishlist_items': wishlist_items}
    )
@login_required
def remove_from_wishlist(request, product_id):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    Wishlist.objects.filter(
        customer=request.user,
        product_id=product_id
    ).delete()

    return redirect('my_wishlist')

@login_required
def add_to_cart(request, product_id):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    if request.method == 'POST':

        cart_item, created = Cart.objects.get_or_create(
            customer=request.user,
            product_id=product_id
        )

        if not created:
            cart_item.quantity += 1
            cart_item.save()

    return redirect('customer_products')

@login_required
def my_cart(request):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    cart_items = Cart.objects.filter(
        customer=request.user
    )

    total = sum(
        item.product.price * item.quantity
        for item in cart_items
    )

    return render(request, 'products/my_cart.html', {
        'cart_items': cart_items,
        'total': total
    })


@login_required
def update_cart(request, product_id):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    if request.method == 'POST':

        cart_item = get_object_or_404(
            Cart,
            customer=request.user,
            product_id=product_id
        )

        action = request.POST.get('action')

        if action == 'increase':
            cart_item.quantity += 1
            cart_item.save()

        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()

    return redirect('my_cart')

@login_required
def remove_from_cart(request, product_id):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    if request.method == 'POST':

        cart_item = get_object_or_404(
            Cart,
            customer=request.user,
            product_id=product_id
        )

        cart_item.delete()

    return redirect('my_cart')


@login_required
def checkout(request):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    # Get addresses belonging to the logged-in customer
    addresses = CustomerAddress.objects.filter(
        customer=request.user
    ).order_by('-is_default', '-created_at')

    if not addresses.exists():
        messages.warning(
            request,
            "Please add a delivery address before checkout."
        )
        return redirect('add_address')

    if request.method == 'POST':

        # Get selected delivery address securely
        address_id = request.POST.get('address')

        selected_address = addresses.filter(
            id=address_id
        ).first()

        if not selected_address:
            messages.error(
                request,
                "Please select a valid delivery address."
            )
            return redirect('checkout')

        with transaction.atomic():

            cart_items = list(
                Cart.objects.filter(
                    customer=request.user
                ).select_related('product')
            )

            if not cart_items:
                return redirect('my_cart')

            product_ids = [item.product_id for item in cart_items]

            locked_products = {
                product.id: product
                for product in Product.objects.select_for_update().filter(
                    id__in=product_ids
                )
            }

            # Check stock availability
            for item in cart_items:

                product = locked_products[item.product_id]

                if product.stock < item.quantity:
                    messages.error(
                        request,
                        f"Only {product.stock} units of "
                        f"{product.name} are available."
                    )
                    return redirect('my_cart')

            total = sum(
                locked_products[item.product_id].price * item.quantity
                for item in cart_items
            )

            # Create order with COD payment details
            order = Order.objects.create(
                customer=request.user,
                total_amount=total,

                # Payment details
                payment_method='COD',
                payment_status='PENDING',

                # Delivery address snapshot
                delivery_full_name=selected_address.full_name,
                delivery_mobile_number=selected_address.mobile_number,
                delivery_house_number=selected_address.house_number,
                delivery_street=selected_address.street,
                delivery_landmark=selected_address.landmark,
                delivery_city=selected_address.city,
                delivery_state=selected_address.state,
                delivery_pincode=selected_address.pincode
            )

            # Create order items and update stock
            for item in cart_items:

                product = locked_products[item.product_id]

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item.quantity,
                    price=product.price
                )

                product.stock -= item.quantity
                product.save(update_fields=['stock'])

                # Clear Redis cache after stock update
                cache.delete('customer_products')

            # Clear cart
            Cart.objects.filter(
                customer=request.user
            ).delete()

        messages.success(
            request,
            "Your order has been placed successfully! "
            "Payment method: Cash on Delivery."
        )

        return redirect('my_orders')

    cart_items = Cart.objects.filter(
        customer=request.user
    ).select_related('product')

    if not cart_items.exists():
        return redirect('my_cart')

    total = sum(
        item.product.price * item.quantity
        for item in cart_items
    )

    return render(
        request,
        'products/checkout.html',
        {
            'cart_items': cart_items,
            'total': total,
            'addresses': addresses
        }
    )



@login_required
def my_orders(request):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    orders = Order.objects.filter(
        customer=request.user
    ).prefetch_related(
        'items__product'
    ).order_by('-created_at')

    return render(
        request,
        'products/my_orders.html',
        {
            'orders': orders
        }
    )



@login_required
def cancel_order(request, order_id):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    if request.method == 'POST':

        with transaction.atomic():

            order = get_object_or_404(
                Order.objects.select_for_update(),
                id=order_id,
                customer=request.user
            )

            if order.status in ['PENDING', 'CONFIRMED']:

                order_items = order.items.all()

                product_ids = [
                    item.product_id for item in order_items
                ]

                products = {
                    product.id: product
                    for product in Product.objects.select_for_update().filter(
                        id__in=product_ids
                    )
                }

                # Restore product stock
                for item in order_items:
                    product = products[item.product_id]
                    product.stock += item.quantity
                    product.save(update_fields=['stock'])

                # Update order status
                order.status = 'CANCELLED'
                order.save(update_fields=['status'])

                messages.success(
                    request,
                    "Order cancelled and product stock restored successfully."
                )

            else:
                messages.error(
                    request,
                    "This order cannot be cancelled."
                )

    return redirect('my_orders')




@login_required
def seller_orders(request):

    if request.user.role != 'SELLER':
        return HttpResponseForbidden("Sellers only.")

    orders = Order.objects.filter(
        items__product__seller=request.user
    ).select_related(
        'customer'
    ).prefetch_related(
        Prefetch(
            'items',
            queryset=OrderItem.objects.filter(
                product__seller=request.user
            ).select_related('product')
        )
    ).order_by('-created_at').distinct()

    # Order summary counts
    total_orders = orders.count()

    confirmed_orders = orders.filter(status='CONFIRMED').count()

    processing_orders = orders.filter(status='PROCESSING').count()

    shipped_orders = orders.filter(status='SHIPPED').count()

    delivered_orders = orders.filter(status='DELIVERED').count()

    return render(
        request,
        'products/seller_orders.html',
        {
            'orders': orders,
            'total_orders': total_orders,
            'confirmed_orders': confirmed_orders,
            'processing_orders': processing_orders,
            'shipped_orders': shipped_orders,
            'delivered_orders': delivered_orders,
        }
    )


@login_required
def admin_orders(request):

    if request.user.role != 'ADMIN':
        return HttpResponseForbidden("Admins only.")

    orders = Order.objects.select_related(
        'customer'
    ).prefetch_related(
        'items__product'
    ).order_by('-created_at')

    return render(
        request,
        'products/admin_orders.html',
        {
            'orders': orders
        }
    )



@login_required
def update_order_status(request, order_id):

    if request.user.role != 'SELLER':
        return HttpResponseForbidden("Sellers only.")

    if request.method == 'POST':

        order = get_object_or_404(
            Order,
            id=order_id,
            items__product__seller=request.user
        )

        new_status = request.POST.get('status')

        valid_statuses = [
            'CONFIRMED',
            'PROCESSING',
            'SHIPPED',
            'DELIVERED',
            'CANCELLED'
        ]

        if new_status in valid_statuses:
            order.status = new_status
            order.save(update_fields=['status'])

            messages.success(
                request,
                "Order status updated successfully!"
            )
        else:
            messages.error(
                request,
                "Invalid order status."
            )

    return redirect('seller_orders')


@login_required
def admin_products(request):

    # Only admin can access this page
    if request.user.role != 'ADMIN':
        return HttpResponseForbidden("Admins only.")

    # Fetch all products with seller details
    products = Product.objects.select_related(
        'seller'
    ).order_by('-created_at')

    return render(
        request,
        'products/admin_products.html',
        {
            'products': products
        }
    )


@login_required
def admin_delete_product(request, product_id):

    if request.user.role != 'ADMIN':
        return HttpResponseForbidden("Admins only.")

    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':

        product.delete()

        # Clear Redis product cache
        cache.delete('customer_products')

        messages.success(
            request,
            'Product deleted successfully!'
        )

        return redirect('admin_products')

    return redirect('admin_products')


@login_required
def seller_delete_product(request, product_id):

    if request.user.role != 'SELLER':
        return HttpResponseForbidden("Sellers only.")

    product = get_object_or_404(
        Product,
        id=product_id,
        seller=request.user
    )

    if request.method == 'POST':

        product.delete()

        # Clear Redis product cache
        cache.delete('customer_products')

        messages.success(
            request,
            'Product deleted successfully!'
        )

        return redirect('seller_my_products')

    return redirect('seller_my_products')


@login_required
def seller_update_stock(request, product_id):

    if request.user.role != 'SELLER':
        return HttpResponseForbidden("Sellers only.")

    if request.method == 'POST':

        product = get_object_or_404(
            Product,
            id=product_id,
            seller=request.user
        )

        action = request.POST.get('action')

        if action == 'increase':
            product.stock += 1

        elif action == 'decrease':
            if product.stock > 0:
                product.stock -= 1

        product.save(update_fields=['stock'])

        # Clear Redis cache
        cache.delete('customer_products')

        messages.success(
            request,
            'Product stock updated successfully!'
        )

    return redirect('seller_my_products')


@login_required
@require_POST
def add_review(request, product_id):

    if request.user.role != 'CUSTOMER':
        return HttpResponseForbidden("Customers only.")

    product = get_object_or_404(Product, id=product_id)

    # Check whether the customer has received this product
    purchased = OrderItem.objects.filter(
        order__customer=request.user,
        order__status='DELIVERED',
        product=product
    ).exists()

    if not purchased:
        messages.error(
            request,
            "You can review this product only after it is delivered."
        )
        return redirect('customer_products')

    # Get rating and comment from the form
    rating = request.POST.get('rating')
    comment = request.POST.get('comment', '').strip()

    # Validate rating
    if not rating or not rating.isdigit() or not 1 <= int(rating) <= 5:
        messages.error(request, "Please select a valid rating from 1 to 5.")
        return redirect('customer_products')

    # Prevent duplicate reviews
    if Review.objects.filter(
        customer=request.user,
        product=product
    ).exists():

        messages.warning(
            request,
            "You have already reviewed this product."
        )

    else:
        Review.objects.create(
            customer=request.user,
            product=product,
            rating=int(rating),
            comment=comment
        )
        # Clear customer product cache after a new review
        cache.clear()

        messages.success(request, "Your review was submitted successfully!")

    return redirect('customer_products')
