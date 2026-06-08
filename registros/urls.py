from django.urls import path
from . import views

urlpatterns = [
    path('', views.calendario_view, name='calendario'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    path('dia/<str:fecha_seleccionada>/', views.detalle_dia_view, name='detalle_dia'), 
    path('dia/<str:fecha_seleccionada>/nuevo-gym/', views.registrar_gym_view, name='registrar_gym'),
    path('dia/<str:fecha_seleccionada>/nuevo-deporte/', views.registrar_deporte_view, name='registrar_deporte'),
]