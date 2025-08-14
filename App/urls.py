from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/shorten/', views.api_shorten, name='api_shorten'),
    path('qr/<str:code>/', views.qr_code_view, name='qr_code'),
    path('stats/<str:code>/', views.stats_view, name='stats'),
    path('<str:code>/', views.redirect_short, name='redirect_short'),
]
