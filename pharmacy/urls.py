from django.urls import path
from . import views

urlpatterns = [
    path('', views.medicine_list, name='medicine_list'),
    path('create/', views.medicine_create, name='medicine_create'),
    path('<int:pk>/', views.medicine_detail, name='medicine_detail'),
    path('<int:pk>/edit/', views.medicine_edit, name='medicine_edit'),
    path('<int:pk>/delete/', views.medicine_delete, name='medicine_delete'),
    path('<int:pk>/sell/', views.medicine_sell, name='medicine_sell'),
    path('sales/', views.medicine_sales, name='medicine_sales'),
    path('low-stock/', views.low_stock, name='low_stock'),
    path('prescriptions/', views.prescription_list, name='prescription_list'),
]
