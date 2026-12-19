from django.urls import path
from . import views

urlpatterns = [
    path('', views.SolutionListCreateView.as_view(), name='solution_list_create'),
    path('<slug:slug>/', views.SolutionDetailView.as_view(), name='solution_detail'),
]
