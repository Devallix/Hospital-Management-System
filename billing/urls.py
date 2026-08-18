from django.urls import path
from . import views

urlpatterns = [
    path('', views.bill_list, name='bill_list'),
    path('create/', views.bill_create, name='bill_create'),
    path('<int:pk>/', views.bill_detail, name='bill_detail'),
    path('<int:pk>/edit/', views.bill_edit, name='bill_edit'),
    path('<int:pk>/delete/', views.bill_delete, name='bill_delete'),
    path('<int:pk>/payment/', views.bill_payment, name='bill_payment'),
    path('<int:pk>/invoice/', views.bill_invoice, name='bill_invoice'),
]
