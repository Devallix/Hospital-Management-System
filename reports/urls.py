from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('reports/', views.report_list, name='report_list'),
    path('reports/patient/', views.report_patient, name='report_patient'),
    path('reports/revenue/', views.report_revenue, name='report_revenue'),
    path('reports/appointment/', views.report_appointment, name='report_appointment'),
]
