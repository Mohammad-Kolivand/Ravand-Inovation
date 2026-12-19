from django.urls import path
from . import views

urlpatterns = [
    path('', views.LicenseListCreateView.as_view(), name='license_list_create'),
    path('<slug:slug>/', views.LicenseDetailView.as_view(), name='license_detail'),
]
