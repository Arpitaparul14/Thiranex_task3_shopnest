from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product, Category, Order, OrderItem, Rating

def get_cart_count(request):
    if request.user.is_authenticated:
        order = Order.objects.filter(user=request.user, status='pending').first()
        if order:
            return order.items.count()
    return 0

def product_list(request):
    q = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    products = Product.objects.all()
    categories = Category.objects.all()
    if q:
        products = products.filter(name__icontains=q)
    if category_id:
        products = products.filter(category_id=category_id)
    return render(request, 'store/product_list.html', {
        'products': products,
        'categories': categories,
        'cart_count': get_cart_count(request),
        'q': q,
    })

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    ratings = Rating.objects.filter(product=product).order_by('-created_at')
    avg_rating = sum(r.stars for r in ratings) / len(ratings) if ratings else 0
    if request.method == 'POST' and request.user.is_authenticated:
        stars  = request.POST.get('stars')
        review = request.POST.get('review')
        Rating.objects.create(product=product, user=request.user, stars=stars, review=review)
        messages.success(request, '⭐ Review added!')
        return redirect('product_detail', pk=pk)
    return render(request, 'store/product_detail.html', {
        'product': product,
        'ratings': ratings,
        'avg_rating': round(avg_rating, 1),
        'cart_count': get_cart_count(request),
    })

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('product_list')
    else:
        form = UserCreationForm()
    return render(request, 'store/register.html', {'form': form, 'cart_count': 0})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('product_list')
    else:
        form = AuthenticationForm()
    return render(request, 'store/login.html', {'form': form, 'cart_count': 0})

def logout_view(request):
    logout(request)
    return redirect('product_list')

@login_required
def cart_view(request):
    order, created = Order.objects.get_or_create(user=request.user, status='pending')
    items = order.items.all()
    total = sum(item.price * item.quantity for item in items)
    return render(request, 'store/cart.html', {
        'items': items,
        'total': total,
        'cart_count': get_cart_count(request),
    })

@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    order, created = Order.objects.get_or_create(user=request.user, status='pending')
    item, created = OrderItem.objects.get_or_create(order=order, product=product,
                                                     defaults={'price': product.price})
    if not created:
        item.quantity += 1
        item.save()
    messages.success(request, f'✅ {product.name} added to cart!')
    return redirect('cart')

@login_required
def remove_from_cart(request, pk):
    item = get_object_or_404(OrderItem, pk=pk)
    item.delete()
    return redirect('cart')

@login_required
def checkout(request):
    order = Order.objects.filter(user=request.user, status='pending').first()
    if not order:
        return redirect('cart')
    if request.method == 'POST':
        order.full_name = request.POST.get('full_name')
        order.phone     = request.POST.get('phone')
        order.address   = request.POST.get('address')
        order.city      = request.POST.get('city')
        order.pincode   = request.POST.get('pincode')
        order.status    = 'confirmed'
        order.total     = sum(item.price * item.quantity for item in order.items.all())
        order.save()
        messages.success(request, '✅ Order placed successfully!')
        return redirect('order_history')
    items = order.items.all()
    total = sum(item.price * item.quantity for item in items)
    return render(request, 'store/checkout.html', {
        'order': order,
        'items': items,
        'total': total,
        'cart_count': get_cart_count(request),
    })

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).exclude(status='pending').order_by('-created_at')
    return render(request, 'store/order_history.html', {
        'orders': orders,
        'cart_count': get_cart_count(request),
    })

@login_required
def cancel_order(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if order.status == 'confirmed':
        order.status = 'cancelled'
        order.save()
        messages.success(request, f'Order #{order.id} cancelled.')
    return redirect('order_history')

# ADMIN VIEWS
def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            messages.error(request, '❌ Admin access only!')
            return redirect('product_list')
        return view_func(request, *args, **kwargs)
    return wrapper

@admin_required
def admin_dashboard(request):
    total_products = Product.objects.count()
    total_orders   = Order.objects.exclude(status='pending').count()
    total_users    = Order.objects.values('user').distinct().count()
    recent_orders  = Order.objects.exclude(status='pending').order_by('-created_at')[:10]
    return render(request, 'store/admin_dashboard.html', {
        'total_products': total_products,
        'total_orders':   total_orders,
        'total_users':    total_users,
        'recent_orders':  recent_orders,
        'cart_count':     get_cart_count(request),
    })

@admin_required
def add_product(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        product = Product(
            name        = request.POST.get('name'),
            description = request.POST.get('description'),
            price       = request.POST.get('price'),
            stock       = request.POST.get('stock'),
            category_id = request.POST.get('category') or None,
        )
        if 'image' in request.FILES:
            product.image = request.FILES['image']
        product.save()
        messages.success(request, '✅ Product added!')
        return redirect('admin_dashboard')
    return render(request, 'store/product_form.html', {'categories': categories, 'action': 'Add'})

@admin_required
def edit_product(request, pk):
    product    = get_object_or_404(Product, pk=pk)
    categories = Category.objects.all()
    if request.method == 'POST':
        product.name        = request.POST.get('name')
        product.description = request.POST.get('description')
        product.price       = request.POST.get('price')
        product.stock       = request.POST.get('stock')
        product.category_id = request.POST.get('category') or None
        if 'image' in request.FILES:
            product.image = request.FILES['image']
        product.save()
        messages.success(request, '✅ Product updated!')
        return redirect('admin_dashboard')
    return render(request, 'store/product_form.html', {
        'product': product,
        'categories': categories,
        'action': 'Edit'
    })

@admin_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, '🗑️ Product deleted!')
    return redirect('admin_dashboard')

@admin_required
def update_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        order.status = request.POST.get('status')
        order.save()
        messages.success(request, f'Order #{order.id} status updated!')
    return redirect('admin_dashboard')