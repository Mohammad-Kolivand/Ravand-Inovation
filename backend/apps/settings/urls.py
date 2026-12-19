from django.urls import path
from . import views

urlpatterns = [
    path('public/', views.SiteSettingPublicView.as_view(), name='site_setting_public'),
    path('', views.SiteSettingListCreateView.as_view(), name='site_setting_list_create'),
    path('<uuid:pk>/', views.SiteSettingDetailView.as_view(), name='site_setting_detail'),
]
