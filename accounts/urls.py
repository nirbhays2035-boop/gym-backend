from django.urls import path
from rest_framework_simplejwt.views import TokenVerifyView
from . import views

urlpatterns = [
    path('register/', views.register, name='auth-register'),
    path('login/', views.login, name='auth-login'),
    path('logout/', views.logout, name='auth-logout'),
    path('token/refresh/', views.refresh_token, name='auth-refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='auth-verify'),
    path('me/', views.MeView.as_view(), name='auth-me'),
    path('change-password/', views.change_password, name='auth-change-password'),
]
