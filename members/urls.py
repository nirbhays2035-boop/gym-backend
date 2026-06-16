from django.urls import path
from . import views

urlpatterns = [
    path('', views.MemberListCreateView.as_view(), name='member-list-create'),
    path('me/', views.my_profile, name='member-me'),
    path('<uuid:id>/', views.MemberDetailView.as_view(), name='member-detail'),
    path('<uuid:member_id>/assign-plan/', views.assign_plan, name='member-assign-plan'),
    path('<uuid:member_id>/subscriptions/', views.member_subscriptions, name='member-subscriptions'),
]
