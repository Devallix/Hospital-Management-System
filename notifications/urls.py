from django.urls import path
from . import views

urlpatterns = [
    path('', views.notification_list, name='notification_list'),
    path('create/', views.notification_create, name='notification_create'),
    path('<int:pk>/read/', views.notification_read, name='notification_read'),
    path('read-all/', views.notification_read_all, name='notification_read_all'),
    path('count/', views.notification_count, name='notification_count'),
]
