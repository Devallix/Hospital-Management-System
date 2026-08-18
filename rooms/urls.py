from django.urls import path
from . import views

urlpatterns = [
    path('floors/', views.floor_list, name='floor_list'),
    path('floors/create/', views.floor_create, name='floor_create'),
    path('floors/<int:pk>/edit/', views.floor_edit, name='floor_edit'),
    path('floors/<int:pk>/delete/', views.floor_delete, name='floor_delete'),
    path('', views.room_list, name='room_list'),
    path('create/', views.room_create, name='room_create'),
    path('<int:pk>/', views.room_detail, name='room_detail'),
    path('<int:pk>/edit/', views.room_edit, name='room_edit'),
    path('beds/', views.bed_list, name='bed_list'),
    path('beds/<int:pk>/manage/', views.bed_manage, name='bed_manage'),
]
