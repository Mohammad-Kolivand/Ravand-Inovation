from django.urls import path
from . import views

urlpatterns = [
    path('', views.MediaFileListCreateView.as_view(), name='media_list_create'),
    path('<uuid:pk>/', views.MediaFileDetailView.as_view(), name='media_detail'),
]
