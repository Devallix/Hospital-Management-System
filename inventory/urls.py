from django.urls import path
from . import views

urlpatterns = [
    path('', views.inventory_list, name='inventory_list'),
    path('create/', views.inventory_create, name='inventory_create'),
    path('<int:pk>/', views.inventory_detail, name='inventory_detail'),
    path('<int:pk>/edit/', views.inventory_edit, name='inventory_edit'),
    path('transactions/', views.inventory_transactions, name='inventory_transactions'),
    path('transactions/create/', views.transaction_create, name='transaction_create'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
]
