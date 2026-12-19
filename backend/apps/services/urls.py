from django.urls import path
from . import views

urlpatterns = [
    path('', views.ServiceListCreateView.as_view(), name='service_list_create'),
    path('<slug:slug>/', views.ServiceDetailView.as_view(), name='service_detail'),
]
