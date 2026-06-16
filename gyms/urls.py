from django.urls import path
from . import views

urlpatterns = [
    path('', views.GymListCreateView.as_view(), name='gym-list-create'),
    path('announcements/', views.AnnouncementListCreateView.as_view(), name='announcement-list-create'),
    path('announcements/mine/', views.member_announcements, name='member-announcements'),
    path('announcements/<uuid:id>/', views.AnnouncementDetailView.as_view(), name='announcement-detail'),
    path('<uuid:id>/', views.GymDetailView.as_view(), name='gym-detail'),
    # Staff
    path('<uuid:gym_id>/staff/', views.GymStaffListView.as_view(), name='gym-staff-list'),
    path('<uuid:gym_id>/staff/add/', views.add_staff, name='gym-staff-add'),
    path('<uuid:gym_id>/staff/<uuid:staff_id>/remove/', views.remove_staff, name='gym-staff-remove'),
    # Amenities
    path('<uuid:gym_id>/amenities/', views.gym_amenities, name='gym-amenities'),
    # Images
    path('<uuid:gym_id>/images/', views.add_gym_image, name='gym-image-add'),
    path('<uuid:gym_id>/images/<uuid:image_id>/', views.delete_gym_image, name='gym-image-delete'),
]
