from django.urls import path
from . import views

app_name = 'gate'

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_presence, name='register'),
    path('manual/', views.manual_register, name='manual'),
    path('face_register_api/', views.face_register_api, name='face_api'),
    path('sync/', views.sync_placeholder, name='sync'),
    path('onboard/', views.onboard, name='onboard'),
]
