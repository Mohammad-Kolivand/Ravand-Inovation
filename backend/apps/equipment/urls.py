from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.EquipmentCategoryListCreateView.as_view(), name='equipment_category_list'),
    path('categories/<slug:slug>/', views.EquipmentCategoryDetailView.as_view(), name='equipment_category_detail'),
    path('', views.EquipmentListCreateView.as_view(), name='equipment_list_create'),
    path('<slug:slug>/', views.EquipmentDetailView.as_view(), name='equipment_detail'),
]
