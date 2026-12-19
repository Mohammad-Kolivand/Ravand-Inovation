from django.urls import path
from . import views

urlpatterns = [
    path('', views.SoftwareListCreateView.as_view(), name='software_list_create'),
    path('<slug:slug>/', views.SoftwareDetailView.as_view(), name='software_detail'),
]
