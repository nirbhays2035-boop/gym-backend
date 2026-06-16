from django.urls import path

from . import views

urlpatterns = [
    path('create-order/', views.create_order, name='payment-create-order'),
    path('verify/', views.verify_payment, name='payment-verify'),
    path('my/', views.my_payments, name='payment-my'),
    path('my/card/', views.my_membership_card, name='payment-my-card'),
    path('qr-checkin/', views.qr_checkin, name='attendance-qr-checkin'),
    path('my/attendance/', views.my_attendance, name='attendance-my'),
    path('all/', views.all_payments, name='payment-all'),
]
