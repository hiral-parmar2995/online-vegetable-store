from django.urls import path
from .views import user_login, user_logout, register, change_password

urlpatterns = [
    path('login/', user_login, name='login'),
    path('logout/', user_logout, name='logout'),
    path('register/', register, name='register'),
    path('change_password/', change_password, name='change_password'),
]
