# FILE: store/models.py
# These are your DATABASE TABLES (from the ER Diagram in the photo)

from django.db import models
from django.contrib.auth.models import User

# --- TABLE 1: Category ---
class Category(models.Model):
    name        = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"

# --- TABLE 2: Brand ---
class Brand(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

# --- TABLE 3: Product ---
class Product(models.Model):
    name        = models.CharField(max_length=200)
    price       = models.DecimalField(max_digits=10, decimal_places=2)
    stock       = models.IntegerField(default=0)
    description = models.TextField(blank=True)
    image       = models.ImageField(upload_to='products/', blank=True)
    category    = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    brand       = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return self.name

# --- TABLE 4: Order ---
class Order(models.Model):
    STATUS_CHOICES = [
        ('Paid',       'Paid'),
        ('Shipped',    'Shipped'),
        ('Processing', 'Processing'),
        ('Delivered',  'Delivered'),
    ]
    customer    = models.ForeignKey(User, on_delete=models.CASCADE)
    order_date  = models.DateTimeField(auto_now_add=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Processing')

    def __str__(self):
        return f"Order #{self.id} by {self.customer.username}"

# --- TABLE 5: OrderItem ---
class OrderItem(models.Model):
    order    = models.ForeignKey(Order, on_delete=models.CASCADE)
    product  = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    price    = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
    
# ============================================================
# ADD THIS TO: store/models.py  (at the bottom)
# ============================================================
 
class Employee(models.Model):
    ROLE_CHOICES = [
        ('Manager',       'Manager'),
        ('Sales Staff',   'Sales Staff'),
        ('Warehouse',     'Warehouse'),
        ('Delivery',      'Delivery'),
    ]
    name       = models.CharField(max_length=100)
    email      = models.EmailField(unique=True)
    phone      = models.CharField(max_length=20, blank=True)
    role       = models.CharField(max_length=50, choices=ROLE_CHOICES, default='Sales Staff')
    salary     = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    hire_date  = models.DateField(auto_now_add=True)
    is_active  = models.BooleanField(default=True)
 
    def __str__(self):
        return f"{self.name} ({self.role})"
 