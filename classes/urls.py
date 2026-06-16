from django.urls import path
from . import views

urlpatterns = [
    path('', views.GymClassListCreateView.as_view(), name='class-list-create'),
    path('my/', views.member_classes, name='member-classes'),
    path('my/bookings/', views.my_bookings, name='my-bookings'),
    path('<uuid:id>/', views.GymClassDetailView.as_view(), name='class-detail'),
    path('<uuid:class_id>/roster/', views.class_roster, name='class-roster'),
    path('<uuid:class_id>/book/', views.book_class, name='book-class'),
    path('<uuid:class_id>/cancel/', views.cancel_booking, name='cancel-booking'),
]
