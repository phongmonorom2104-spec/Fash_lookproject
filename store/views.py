# FILE: store/views.py
# Each function = one page
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages                    # ← ADD
from django.db.models import Sum, Count               # ← ADD
from django.utils import timezone                     # ← ADD
from datetime import timedelta                        # ← ADD
from .models import Product, Category, Order, OrderItem, Brand, Employee  # ← ADD Brand, Employee
from decimal import Decimal
from django.contrib.auth.models import User
# ──────────────────────────────────────────
# PAGE 1: HOME PAGE
# ──────────────────────────────────────────
def home(request):
    # Get 4 newest products to show on homepage
    new_arrivals = Product.objects.order_by('-id')[:4]
    categories   = Category.objects.all()
    return render(request, 'home.html', {
        'new_arrivals': new_arrivals,
        'categories':   categories,
    })

# ──────────────────────────────────────────
# PAGE 2: PRODUCT CATALOG
# ──────────────────────────────────────────
def catalog(request):
    products   = Product.objects.all()
    categories = Category.objects.all()

    # Filter by category if user clicks one
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    # Filter by price
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    return render(request, 'catalog.html', {
        'products':   products,
        'categories': categories,
    })

# ──────────────────────────────────────────
# PAGE 3: PRODUCT DETAIL
# ──────────────────────────────────────────
def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'product_detail.html', {'product': product})
def product_list(request):
    products = Product.objects.all()
    return render(request, 'admin/product_list.html', {'products': products})

# ──────────────────────────────────────────
# PAGE 4: SHOPPING CART
# ──────────────────────────────────────────
def cart(request):
    cart_items = []
    total      = Decimal('0')    # ← change from 0 to Decimal('0')
    cart       = request.session.get('cart', {})

    for product_id, quantity in cart.items():
        product  = Product.objects.get(id=product_id)
        subtotal = product.price * quantity
        total   += subtotal
        cart_items.append({
            'product':  product,
            'quantity': quantity,
            'subtotal': subtotal,
        })

    shipping   = Decimal('5.00') if total > 0 else Decimal('0')  # ← fix this
    return render(request, 'cart.html', {
        'cart_items':  cart_items,
        'total':       total,
        'shipping':    shipping,
        'grand_total': total + shipping,   # ← now both are Decimal ✅
    })

def add_to_cart(request, id):
    cart          = request.session.get('cart', {})
    cart[str(id)] = cart.get(str(id), 0) + 1
    request.session['cart'] = cart
    return redirect('cart')

def remove_from_cart(request, id):
    cart = request.session.get('cart', {})
    if str(id) in cart:
        del cart[str(id)]
    request.session['cart'] = cart
    return redirect('cart')
# ──────────────────────────────────────────
# PAGE 5: CHECKOUT
# ──────────────────────────────────────────
@login_required
def checkout(request):
    cart     = request.session.get('cart', {})
    cart_items = []
    total    = Decimal('0')

    for product_id, quantity in cart.items():
        product  = Product.objects.get(id=product_id)
        subtotal = product.price * quantity
        total   += subtotal
        cart_items.append({'product': product, 'quantity': quantity, 'subtotal': subtotal})

    if request.method == 'POST':
        # Save the order to database
        order = Order.objects.create(
            customer=request.user,
            total_price=total + Decimal('5.00'),
            status='Processing'
        )
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['product'].price,
            )
        request.session['cart'] = {}    # Clear cart
        return render(request, 'order_success.html', {'order': order})

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total':      total,
        'shipping':   Decimal('5.00'),
        'grand_total': total + Decimal('5.00'),
    })

# ──────────────────────────────────────────
# ADMIN DASHBOARD
# ──────────────────────────────────────────
def admin_dashboard(request):
    total_products  = Product.objects.count()
    total_orders    = Order.objects.count()
    total_customers = User.objects.count()   # FIXED

    recent_orders   = Order.objects.order_by('-order_date')[:5]
    low_stock       = Product.objects.filter(stock__lt=5)

    return render(request, 'admin/dashboard.html', {
        'total_products':  total_products,
        'total_orders':    total_orders,
        'total_customers': total_customers,
        'recent_orders':   recent_orders,
        'low_stock':       low_stock,
    })

# ──────────────────────────────────────────
# LOGIN / LOGOUT / REGISTER
# ──────────────────────────────────────────
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})


 
@login_required
def product_add(request):
    categories = Category.objects.all()
    brands     = Brand.objects.all()
    if request.method == 'POST':
        Product.objects.create(
            name        = request.POST['name'],
            price       = request.POST['price'],
            stock       = request.POST['stock'],
            description = request.POST.get('description', ''),
            category_id = request.POST.get('category') or None,
            brand_id    = request.POST.get('brand') or None,
            image       = request.FILES.get('image'),
        )
        messages.success(request, 'Product added successfully!')
        return redirect('product_list')
    return render(request, 'admin/product_form.html', {
        'categories': categories,
        'brands':     brands,
        'action':     'Add',
    })
 
@login_required
def product_edit(request, id):
    product    = get_object_or_404(Product, id=id)
    categories = Category.objects.all()
    brands     = Brand.objects.all()
    if request.method == 'POST':
        product.name        = request.POST['name']
        product.price       = request.POST['price']
        product.stock       = request.POST['stock']
        product.description = request.POST.get('description', '')
        product.category_id = request.POST.get('category') or None
        product.brand_id    = request.POST.get('brand') or None
        if request.FILES.get('image'):
            product.image = request.FILES['image']
        product.save()
        messages.success(request, 'Product updated successfully!')
        return redirect('product_list')
    return render(request, 'admin/product_form.html', {
        'product':    product,
        'categories': categories,
        'brands':     brands,
        'action':     'Edit',
    })
 
@login_required
def product_delete(request, id):
    product = get_object_or_404(Product, id=id)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted!')
        return redirect('product_list')
    return render(request, 'admin/confirm_delete.html', {
        'item_name': product.name,
        'cancel_url': 'product_list',
    })
 
 
# ══════════════════════════════════════════════════════
#  ADMIN — EMPLOYEES (List, Add, Edit, Delete)
# ══════════════════════════════════════════════════════
 
@login_required
def employee_list(request):
    employees = Employee.objects.all()
    return render(request, 'admin/employee_list.html', {'employees': employees})
@login_required
def employee_add(request):
    if request.method == 'POST':
        Employee.objects.create(
            name      = request.POST['name'],
            email     = request.POST['email'],
            phone     = request.POST.get('phone', ''),
            role      = request.POST['role'],
            salary    = request.POST['salary'],
            is_active = True,
        )
        messages.success(request, 'Employee added successfully!')
        return redirect('employee_list')
    roles = Employee.ROLE_CHOICES
    return render(request, 'admin/employee_form.html', {'action': 'Add', 'roles': roles})
 
@login_required
def employee_edit(request, id):
    employee = get_object_or_404(Employee, id=id)
    if request.method == 'POST':
        employee.name      = request.POST['name']
        employee.email     = request.POST['email']
        employee.phone     = request.POST.get('phone', '')
        employee.role      = request.POST['role']
        employee.salary    = request.POST['salary']
        employee.is_active = 'is_active' in request.POST
        employee.save()
        messages.success(request, 'Employee updated successfully!')
        return redirect('employee_list')
    roles = Employee.ROLE_CHOICES
    return render(request, 'admin/employee_form.html', {
        'employee': employee,
        'action':   'Edit',
        'roles':    roles,
    })
 
@login_required
def employee_delete(request, id):
    employee = get_object_or_404(Employee, id=id)
    if request.method == 'POST':
        employee.delete()
        messages.success(request, 'Employee deleted!')
        return redirect('employee_list')
    return render(request, 'admin/confirm_delete.html', {
        'item_name':  employee.name,
        'cancel_url': 'employee_list',
    })

 
 
# ══════════════════════════════════════════════════════
#  ADMIN — ORDERS
# ══════════════════════════════════════════════════════
 
@login_required
def order_list(request):
    orders = Order.objects.select_related('customer').order_by('-order_date')
    return render(request, 'admin/order_list.html', {'orders': orders})
 
@login_required
def order_detail_admin(request, id):
    order = get_object_or_404(Order, id=id)
    items = OrderItem.objects.filter(order=order).select_related('product')
    if request.method == 'POST':
        order.status = request.POST['status']
        order.save()
        messages.success(request, 'Order status updated!')
        return redirect('order_list')
    return render(request, 'admin/order_detail.html', {'order': order, 'items': items})


@login_required
def customer_list(request):
    customers = User.objects.all()
    return render(request, 'admin/customer_list.html', {
        'customers': customers
    })