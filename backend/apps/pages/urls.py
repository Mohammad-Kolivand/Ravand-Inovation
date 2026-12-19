from django.urls import path
from . import views

urlpatterns = [
    path('', views.PageListCreateView.as_view(), name='page_list_create'),
    path('sections/', views.PageSectionListCreateView.as_view(), name='page_section_list_create'),
    path('sections/<uuid:pk>/', views.PageSectionDetailView.as_view(), name='page_section_detail'),
    path('<slug:slug>/', views.PageDetailView.as_view(), name='page_detail'),
]
