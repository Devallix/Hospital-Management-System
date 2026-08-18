from django.urls import path
from . import views

urlpatterns = [
    path('', views.reception_desk, name='reception_desk'),
    path('admissions/', views.admission_list, name='admission_list'),
    path('admissions/create/', views.admission_create, name='admission_create'),
    path('admissions/<int:pk>/', views.admission_detail, name='admission_detail'),
    path('admissions/<int:pk>/discharge/', views.admission_discharge, name='admission_discharge'),
    path('walk-ins/', views.walkin_list, name='walkin_list'),
    path('walk-ins/create/', views.walkin_create, name='walkin_create'),
    path('walk-ins/<int:pk>/edit/', views.walkin_edit, name='walkin_edit'),
]
