from django.urls import path
from . import views

urlpatterns = [
    path('test-types/', views.lab_test_list, name='lab_test_list'),
    path('test-types/create/', views.lab_test_create, name='lab_test_create'),
    path('test-types/<int:pk>/edit/', views.lab_test_edit, name='lab_test_edit'),
    path('orders/', views.lab_order_list, name='lab_order_list'),
    path('orders/create/', views.lab_order_create, name='lab_order_create'),
    path('orders/<int:pk>/', views.lab_order_detail, name='lab_order_detail'),
    path('orders/<int:order_pk>/report/create/', views.lab_report_create, name='lab_report_create'),
    path('reports/', views.lab_reports, name='lab_reports'),
    path('reports/<int:pk>/verify/', views.lab_report_verify, name='lab_report_verify'),
]
