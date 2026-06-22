from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.project_list, name='list'),
    path('project/<int:pk>/', views.project_detail, name='detail'),
    path('project/create/', views.project_create, name='create'),
    path('project/<int:pk>/edit/', views.project_edit, name='edit'),
    path('project/<int:pk>/finish/', views.project_finish, name='finish'),
    path('project/<int:pk>/join/', views.project_join, name='join'),
    path('project/<int:pk>/favorite/', views.favorite_toggle, name='favorite_toggle'),
    path('favorites/', views.favorites_list, name='favorites'),
]
