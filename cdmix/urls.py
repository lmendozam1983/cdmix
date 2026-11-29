from django.urls import path
from . import views

urlpatterns = [
    path('', views.create_cd, name='create_cd'),
    path('cd/<uuid:uuid>/', views.cd_detail, name='cd_detail'),
]