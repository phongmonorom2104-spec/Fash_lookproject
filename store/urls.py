# FILE: store/urls.py
# Complete URL file — replace your current one with this
 
from django.urls import path
from . import views
 
urlpatterns = [
 
    # ── Public Pages ──────────────────────────────────
    path('',                          views.home,             name='home'),
    path('catalog/',                  views.catalog,          name='catalog'),
    path('product/<int:id>/',         views.product_detail,   name='product_detail'),
    path('cart/',                     views.cart,             name='cart'),
    path('checkout/',                 views.checkout,         name='checkout'),
    path('add-to-cart/<int:id>/',     views.add_to_cart,      name='add_to_cart'),
    path('remove-from-cart/<int:id>/',views.remove_from_cart, name='remove_from_cart'),
    path('login/',                    views.login_view,       name='login'),
    path('logout/',                   views.logout_view,      name='logout'),
    path('register/',                 views.register_view,    name='register'),
 
    # ── Admin Dashboard ────────────────────────────────
    path('admin-dashboard/',          views.admin_dashboard,  name='admin_dashboard'),
 
    # ── Admin: Products ────────────────────────────────
    path('admin-dashboard/products/',              views.product_list,   name='product_list'),
    path('admin-dashboard/products/add/',          views.product_add,    name='product_add'),
    path('admin-dashboard/products/edit/<int:id>/',views.product_edit,   name='product_edit'),
    path('admin-dashboard/products/delete/<int:id>/',views.product_delete,name='product_delete'),
 
    # ── Admin: Employees ───────────────────────────────
    path('admin-dashboard/employees/',               views.employee_list,   name='employee_list'),
    path('admin-dashboard/employees/add/',           views.employee_add,    name='employee_add'),
    path('admin-dashboard/employees/edit/<int:id>/', views.employee_edit,   name='employee_edit'),
    path('admin-dashboard/employees/delete/<int:id>/',views.employee_delete,name='employee_delete'),
 
    # ── Admin: Orders ──────────────────────────────────
    path('admin-dashboard/orders/',                  views.order_list,      name='order_list'),
    path('admin-dashboard/orders/<int:id>/',         views.order_detail_admin, name='order_detail_admin'),

    # ── Admin: customers ──────────────────────────────────
    path('admin-dashboard/customers/',               views.customer_list,   name='customer_list'),
]