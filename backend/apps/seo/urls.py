from django.urls import path
from . import views

urlpatterns = [
    path('', views.SEOSettingListCreateView.as_view(), name='seo_list_create'),
    path('<uuid:pk>/', views.SEOSettingDetailView.as_view(), name='seo_detail'),
]
