# FILE: store/admin.py
# This lets you manage products in Django admin

from django.contrib import admin
from .models import Category, Brand, Product, Order, OrderItem

admin.site.register(Category)
admin.site.register(Brand)
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(OrderItem)

# Change the admin title
admin.site.site_header  = "Fash Look Admin"
admin.site.site_title   = "Fash Look"
admin.site.index_title  = "Admin Dashboard"