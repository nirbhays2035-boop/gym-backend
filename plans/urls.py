from django.urls import path
from . import views

urlpatterns = [
    path('', views.PlanListCreateView.as_view(), name='plan-list-create'),
    path('<uuid:id>/', views.PlanDetailView.as_view(), name='plan-detail'),
]
